"""
Gruha Alankara - Interior Design Platform with AR and AI Integration
Main Flask Application Entry Point

Author: College Project
Version: 1.0
"""

import os
import sys
import json
import logging
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename

# Setup AI processing logging
log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logs')
os.makedirs(log_dir, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(log_dir, 'ai_processing.log')),
        logging.StreamHandler()
    ]
)
ai_logger = logging.getLogger('GruhaAlankara')

# Import configuration
from config import config

# Import models
from models import db, User, Design, DesignRecommendation, Furniture, Booking
from models import seed_furniture, test_crud_operations

# Import AI modules
from ai_module import (
    DesignAgent, 
    ImageProcessor, 
    RoomDetector,
    RoomClassifier,
    StyleClassifier,
    DesignBuddy,
    TTSGenerator,
    RecommendationEngine
)


def normalize_recommendations(recommendations) -> dict:
    """
    Ensure recommendations dictionary has all required fields for the template.
    Handles both string JSON and dict inputs, and maps AI output keys to template keys.
    
    Args:
        recommendations: JSON string or dict containing AI recommendations
        
    Returns:
        dict: Normalized recommendations with all required fields
    """
    # Parse JSON string if needed
    if isinstance(recommendations, str):
        try:
            data = json.loads(recommendations)
        except (json.JSONDecodeError, TypeError):
            # If parsing fails, create default structure
            data = {}
    elif isinstance(recommendations, dict):
        data = recommendations.copy()
    else:
        data = {}
    
    # Ensure all required fields exist with defaults
    defaults = {
        'room_type': data.get('room_type', 'Unknown'),
        'style': data.get('style', 'Modern'),
        # Map color_palette to color_scheme for template compatibility
        'color_scheme': {
            'primary': data.get('color_palette', {}).get('primary', 'White'),
            'secondary': data.get('color_palette', {}).get('secondary', 'Gray'),
            'accent': data.get('color_palette', {}).get('accent', 'Blue'),
            'description': data.get('color_palette', {}).get('description', 'A balanced color palette')
        },
        # Map recommended_furniture to furniture_recommendations for template compatibility
        'furniture_recommendations': data.get('recommended_furniture', []),
        'budget_range': data.get('budget_range', '$2,000 - $10,000'),
        'ai_insights': data.get('ai_insights', [
            'Consider the natural lighting in your space',
            'Add plants for a fresh atmosphere',
            'Layer textures for visual interest'
        ])
    }
    
    # Update data with defaults (preserving any existing values)
    for key, value in defaults.items():
        if key not in data:
            data[key] = value
    
    return data


def create_app(config_name='development'):
    """
    Application factory for creating Flask app
    
    Args:
        config_name: Configuration name (development, production, testing)
        
    Returns:
        Flask application instance
    """
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    
    # Register template filters
    @app.template_filter('fromjson')
    def fromjson_filter(s):
        """Parse JSON string in Jinja2 templates"""
        if isinstance(s, str):
            try:
                return json.loads(s)
            except:
                return {}
        return s
    
    # Ensure upload directories exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['AUDIO_FOLDER'], exist_ok=True)
    os.makedirs(os.path.join(app.config['BASE_DIR'], 'database'), exist_ok=True)
    
    # ==================== ROUTES ====================
    
    @app.route('/')
    def index():
        """Home page"""
        return render_template('index.html')
    
    @app.route('/register', methods=['GET', 'POST'])
    def register():
        """User registration"""
        if request.method == 'POST':
            username = request.form.get('username')
            email = request.form.get('email')
            password = request.form.get('password')
            
            # Check if user exists
            if User.query.filter_by(username=username).first():
                flash('Username already exists', 'danger')
                return redirect(url_for('register'))
            
            if User.query.filter_by(email=email).first():
                flash('Email already registered', 'danger')
                return redirect(url_for('register'))
            
            # Create new user
            user = User(username=username, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        
        return render_template('register.html')
    
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        """User login"""
        if request.method == 'POST':
            username = request.form.get('username')
            password = request.form.get('password')
            
            user = User.query.filter_by(username=username).first()
            
            if user and user.check_password(password):
                session['user_id'] = user.id
                session['username'] = user.username
                flash('Login successful!', 'success')
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid username or password', 'danger')
        
        return render_template('login.html')
    
    @app.route('/logout')
    def logout():
        """User logout"""
        session.clear()
        flash('You have been logged out', 'info')
        return redirect(url_for('index'))
    
    @app.route('/dashboard')
    def dashboard():
        """User dashboard"""
        if 'user_id' not in session:
            flash('Please login to access dashboard', 'warning')
            return redirect(url_for('login'))
        
        user = User.query.get(session['user_id'])
        designs = DesignRecommendation.query.filter_by(user_id=user.id)\
            .order_by(DesignRecommendation.upload_time.desc()).all()
        
        # Get user's bookings
        bookings = Booking.query.filter_by(user_id=user.id).all()
        
        return render_template('dashboard.html', user=user, designs=designs, bookings=bookings)
    
    @app.route('/furniture')
    def furniture():
        """Furniture catalog page"""
        category = request.args.get('category')
        if category:
            items = Furniture.query.filter_by(category=category).all()
        else:
            items = Furniture.query.all()
        
        # Get unique categories
        categories = db.session.query(Furniture.category).distinct().all()
        categories = [c[0] for c in categories]
        
        return render_template('furniture.html', furniture=items, categories=categories)
    
    @app.route('/book_furniture/<int:furniture_id>', methods=['POST'])
    def book_furniture(furniture_id):
        """Book a furniture item"""
        if 'user_id' not in session:
            flash('Please login to book furniture', 'warning')
            return redirect(url_for('login'))
        
        furniture = Furniture.query.get_or_404(furniture_id)
        
        # Create booking
        booking = Booking(
            user_id=session['user_id'],
            furniture_id=furniture_id,
            booking_date=datetime.now()
        )
        db.session.add(booking)
        db.session.commit()
        
        flash(f'Successfully booked {furniture.name}!', 'success')
        return redirect(url_for('dashboard'))
    
    @app.route('/upload', methods=['GET', 'POST'])
    def upload():
        """Image upload page"""
        if request.method == 'POST':
            if 'room_image' not in request.files:
                flash('No file uploaded', 'danger')
                return redirect(request.url)
            
            file = request.files['room_image']
            
            if file.filename == '':
                flash('No file selected', 'danger')
                return redirect(request.url)
            
            # Validate extension
            allowed_extensions = app.config['ALLOWED_EXTENSIONS']
            ext = file.filename.rsplit('.', 1)[-1].lower() if '.' in file.filename else ''
            
            if ext not in allowed_extensions:
                flash('Invalid file type. Allowed: png, jpg, jpeg, gif, webp', 'danger')
                return redirect(request.url)
            
            # Save file
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"room_{timestamp}.{ext}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            try:
                # Process image and generate recommendations
                processor = ImageProcessor()
                detector = RoomDetector()
                agent = DesignAgent()
                
                # Process image
                processed_image = processor.process_image(filepath)
                
                # Detect room type
                room_type = detector.detect_room_type(processed_image)
                
                # Generate recommendations
                recommendations = agent.generate_recommendations(room_type)
                
                # Save to database (using both models for compatibility)
                user_id = session.get('user_id')
                
                # Save to Design table
                design = Design(
                    user_id=user_id,
                    image_path=filename,
                    generated_style=room_type,
                    ai_recommendation=recommendations
                )
                db.session.add(design)
                
                # Also save to DesignRecommendation for backward compatibility
                design_rec = DesignRecommendation(
                    user_id=user_id,
                    image_name=filename,
                    upload_time=datetime.now(),
                    detected_room_type=room_type,
                    suggested_design=recommendations
                )
                db.session.add(design_rec)
                db.session.commit()
                
                return redirect(url_for('result', filename=filename, room_type=room_type, recommendations=recommendations))
                
            except Exception as e:
                flash(f'Error processing image: {str(e)}', 'danger')
                return redirect(request.url)
        
        return render_template('upload.html')
    
    @app.route('/result')
    def result():
        """Results page"""
        filename = request.args.get('filename')
        room_type = request.args.get('room_type', 'Unknown')
        recommendations = request.args.get('recommendations', '')
        
        if not filename:
            flash('No results found', 'warning')
            return redirect(url_for('index'))
        
        # Normalize recommendations to ensure all required fields exist
        normalized_recommendations = normalize_recommendations(recommendations)
        
        # Generate TTS audio
        try:
            from gtts import gTTS
            
            audio_dir = app.config['AUDIO_FOLDER']
            os.makedirs(audio_dir, exist_ok=True)
            
            # Format text for speech using normalized data
            text = f"Welcome! I've analyzed your {normalized_recommendations.get('room_type', 'room')} and generated {normalized_recommendations.get('style', 'modern')} style recommendations. "
            text += f"The color scheme includes {normalized_recommendations.get('color_scheme', {}).get('description', 'a balanced palette')}. "
            text += "Check the screen for detailed furniture and layout suggestions."
            
            # Generate audio file
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            audio_filename = f"audio_{timestamp}.mp3"
            audio_path = os.path.join(audio_dir, audio_filename)
            
            tts = gTTS(text=text, lang='en', slow=False)
            tts.save(audio_path)
            
        except Exception as e:
            print(f"TTS Error: {e}")
            audio_filename = None
        
        return render_template('result.html',
                             filename=filename, 
                             room_type=room_type, 
                             recommendations=json.dumps(normalized_recommendations),
                             audio_file=audio_filename)
    
    @app.route('/uploads/<filename>')
    def uploaded_file(filename):
        """Serve uploaded files"""
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)
    
    @app.route('/audio/<filename>')
    def play_audio(filename):
        """Serve audio files"""
        return send_from_directory(app.config['AUDIO_FOLDER'], filename)
    
    @app.route('/history')
    def history():
        """History page"""
        if 'user_id' in session:
            designs = DesignRecommendation.query.filter_by(user_id=session['user_id'])\
                .order_by(DesignRecommendation.upload_time.desc()).all()
        else:
            designs = DesignRecommendation.query.order_by(DesignRecommendation.upload_time.desc()).all()
        
        return render_template('history.html', designs=designs)
    
    @app.route('/chat', methods=['GET', 'POST'])
    def chat():
        """Design Buddy AI Chat Interface"""
        if request.method == 'POST':
            user_message = request.form.get('message', '')
            language = request.form.get('language', 'en')
            room_type = request.form.get('room_type', 'living_room')
            
            if user_message:
                # Initialize Design Buddy
                buddy = DesignBuddy()
                response = buddy.chat(user_message, room_type, language)
                return render_template('chat.html', 
                                   user_message=user_message, 
                                   bot_response=response,
                                   language=language)
        
        return render_template('chat.html')
    
    @app.route('/api/ai/analyze', methods=['POST'])
    def api_ai_analyze():
        """API endpoint for AI analysis"""
        from flask import jsonify
        
        data = request.get_json() or {}
        image_path = data.get('image_path')
        room_type = data.get('room_type')
        
        try:
            # Process image if provided
            if image_path:
                processor = ImageProcessor()
                detector = RoomDetector()
                
                processed = processor.process_image(image_path)
                room_type = detector.detect_room_type(processed)
            
            # Generate recommendations
            agent = DesignAgent()
            recommendations = agent.generate_recommendations(room_type or 'living_room')
            
            return jsonify({
                'success': True,
                'room_type': room_type,
                'recommendations': json.loads(recommendations) if isinstance(recommendations, str) else recommendations
            })
        except Exception as e:
            return jsonify({
                'success': False,
                'error': str(e)
            }), 500
    
    @app.route('/api/ai/chat', methods=['POST'])
    def api_ai_chat():
        """API endpoint for Design Buddy chat"""
        from flask import jsonify
        
        data = request.get_json() or {}
        message = data.get('message', '')
        room_type = data.get('room_type', 'living_room')
        language = data.get('language', 'en')
        
        try:
            buddy = DesignBuddy()
            response = buddy.chat(message, room_type, language)
            
            return jsonify({
                'success': True,
                'response': response,
                'language': language
            })
        except Exception as e:
            return jsonify({
                'success': False,
                'error': str(e)
            }), 500
    
    @app.route('/api/ai/tts', methods=['POST'])
    def api_ai_tts():
        """API endpoint for TTS generation"""
        from flask import jsonify
        
        data = request.get_json() or {}
        text = data.get('text', '')
        language = data.get('language', 'en')
        
        if not text:
            return jsonify({'success': False, 'error': 'No text provided'}), 400
        
        try:
            generator = TTSGenerator()
            audio_path = generator.generate_speech(text, language)
            
            if audio_path:
                return jsonify({
                    'success': True,
                    'audio_url': f"/audio/{os.path.basename(audio_path)}"
                })
            else:
                return jsonify({'success': False, 'error': 'TTS generation failed'}), 500
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    # ==================== ERROR HANDLERS ====================
    
    @app.errorhandler(404)
    def not_found(error):
        return render_template('error.html', error='Page not found'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('error.html', error='Internal server error'), 500
    
    return app


# ==================== MAIN ====================

if __name__ == '__main__':
    # Create application
    app = create_app('development')
    
    # Create database tables and seed data
    with app.app_context():
        db.create_all()
        print("Database tables created!")
        
        # Check if furniture exists, if not seed it
        if Furniture.query.count() == 0:
            seed_furniture()
            print("Furniture data seeded!")
        
        # Run CRUD tests
        test_crud_operations()
    
    print("\n" + "="*50)
    print("Gruha Alankara - Interior Design Platform")
    print("="*50)
    print("Starting server at: http://127.0.0.1:5000")
    print("="*50 + "\n")
    
    app.run(debug=True, host='127.0.0.1', port=5000)

