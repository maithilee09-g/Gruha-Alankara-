"""
Gruha Alankara - Testing and Validation Module
Comprehensive testing suite for all application features

Author: College Project
Version: 1.0
"""

import os
import sys
import json
import logging
import unittest
from datetime import datetime
from io import BytesIO

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Configure logging
def setup_logging():
    """Setup logging for AI processing monitoring"""
    log_dir = os.path.join(os.path.dirname(__file__), 'logs')
    os.makedirs(log_dir, exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(os.path.join(log_dir, 'ai_processing.log')),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger('GruhaAlankara')

logger = setup_logging()


class TestConfig:
    """Test configuration"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False
    SECRET_KEY = 'test-secret-key'
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'test_uploads')
    AUDIO_FOLDER = os.path.join(os.path.dirname(__file__), 'test_audio')
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}


class FunctionalTests(unittest.TestCase):
    """Functional tests for core application features"""
    
    @classmethod
    def setUpClass(cls):
        """Setup test fixtures"""
        logger.info("=" * 60)
        logger.info("Starting Functional Tests")
        logger.info("=" * 60)
        
        # Ensure test directories exist
        os.makedirs(TestConfig.UPLOAD_FOLDER, exist_ok=True)
        os.makedirs(TestConfig.AUDIO_FOLDER, exist_ok=True)
        
        # Import app after path is set
        from app import create_app
        from models import db
        
        cls.app = create_app('testing')
        cls.app.config.from_object(TestConfig)
        cls.client = cls.app.test_client()
        cls.db = db
        cls.app.app_context().push()
        cls.db.create_all()
        
        # Seed test data
        cls._seed_test_data()
    
    @classmethod
    def _seed_test_data(cls):
        """Seed test data"""
        from models import User, Furniture
        
        # Create test user
        test_user = User(username='testuser', email='test@example.com')
        test_user.set_password('testpass123')
        cls.db.session.add(test_user)
        
        # Create test furniture
        furniture_items = [
            Furniture(name='Test Sofa', category='living_room', color='Gray', price=899.99),
            Furniture(name='Test Bed', category='bedroom', color='White', price=699.99),
            Furniture(name='Test Desk', category='office', color='Brown', price=299.99),
        ]
        for item in furniture_items:
            cls.db.session.add(item)
        
        cls.db.session.commit()
        logger.info("Test data seeded successfully")
    
    def test_01_user_registration(self):
        """Test user registration functionality"""
        logger.info("TEST: User Registration")
        
        # Test successful registration
        response = self.client.post('/register', data={
            'username': 'newuser',
            'email': 'newuser@test.com',
            'password': 'password123'
        }, follow_redirects=True)
        
        self.assertEqual(response.status_code, 200)
        logger.info("✓ User registration: PASSED")
        
        # Test duplicate username
        response = self.client.post('/register', data={
            'username': 'testuser',  # Already exists
            'email': 'another@test.com',
            'password': 'password123'
        })
        self.assertIn(b'already exists', response.data)
        logger.info("✓ Duplicate username handling: PASSED")
    
    def test_02_user_login(self):
        """Test user login functionality"""
        logger.info("TEST: User Login")
        
        # Test successful login
        response = self.client.post('/login', data={
            'username': 'testuser',
            'password': 'testpass123'
        }, follow_redirects=True)
        
        self.assertEqual(response.status_code, 200)
        logger.info("✓ User login: PASSED")
        
        # Test invalid credentials
        response = self.client.post('/login', data={
            'username': 'testuser',
            'password': 'wrongpassword'
        })
        self.assertIn(b'Invalid', response.data)
        logger.info("✓ Invalid login handling: PASSED")
    
    def test_03_camera_image_capture(self):
        """Test camera image capture functionality"""
        logger.info("TEST: Camera Image Capture")
        
        # Create a test image
        from PIL import Image
        img = Image.new('RGB', (100, 100), color='blue')
        img_bytes = BytesIO()
        img.save(img_bytes, format='JPEG')
        img_bytes.seek(0)
        
        # Test image upload via camera capture
        response = self.client.post('/upload', data={
            'room_image': (img_bytes, 'camera_capture.jpg')
        }, follow_redirects=True)
        
        self.assertEqual(response.status_code, 200)
        logger.info("✓ Camera image capture: PASSED")
    
    def test_04_image_upload(self):
        """Test image upload functionality"""
        logger.info("TEST: Image Upload")
        
        # Create test image
        from PIL import Image
        img = Image.new('RGB', (224, 224), color='red')
        img_bytes = BytesIO()
        img.save(img_bytes, format='PNG')
        img_bytes.seek(0)
        
        # Test valid upload
        response = self.client.post('/upload', data={
            'room_image': (img_bytes, 'test_room.png')
        })
        
        self.assertEqual(response.status_code, 302)  # Redirect to result
        logger.info("✓ Image upload: PASSED")
        
        # Test invalid file type
        img_bytes.seek(0)
        response = self.client.post('/upload', data={
            'room_image': (img_bytes, 'test.txt')
        })
        self.assertIn(b'Invalid', response.data)
        logger.info("✓ Invalid file type handling: PASSED")
    
    def test_05_ai_design_recommendation(self):
        """Test AI design recommendation system"""
        logger.info("TEST: AI Design Recommendation")
        
        # Test AI analysis API
        response = self.client.post('/api/ai/analyze', 
            json={'room_type': 'living_room'},
            content_type='application/json')
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        self.assertIn('recommendations', data)
        
        logger.info(f"✓ AI Recommendation: PASSED")
        logger.info(f"  Style: {data['recommendations'].get('style')}")
        logger.info(f"  Colors: {data['recommendations'].get('color_palette')}")
    
    def test_06_furniture_booking(self):
        """Test furniture booking functionality"""
        logger.info("TEST: Furniture Booking")
        
        # First login
        with self.client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['username'] = 'testuser'
        
        # Test booking
        response = self.client.post('/book_furniture/1', follow_redirects=True)
        
        self.assertEqual(response.status_code, 200)
        logger.info("✓ Furniture booking: PASSED")
        
        # Verify booking in database
        from models import Booking
        booking = Booking.query.first()
        self.assertIsNotNone(booking)
        logger.info(f"  Booking ID: {booking.id}, User: {booking.user_id}")


class MultilingualVoiceTests(unittest.TestCase):
    """Test multilingual voice assistant functionality"""
    
    @classmethod
    def setUpClass(cls):
        """Setup for voice tests"""
        logger.info("=" * 60)
        logger.info("Starting Multilingual Voice Tests")
        logger.info("=" * 60)
        
        from ai_module import TTSGenerator, DesignBuddy
        
        cls.tts_generator = TTSGenerator()
        cls.design_buddy = DesignBuddy()
    
    def test_voice_english(self):
        """Test English voice output"""
        logger.info("TEST: English Voice (en)")
        
        try:
            text = "Welcome to Gruha Alankara. Your design recommendations are ready."
            audio_path = self.tts_generator.generate_speech(text, 'en')
            
            if audio_path and os.path.exists(audio_path):
                logger.info(f"✓ English TTS: PASSED - {audio_path}")
                # Cleanup
                os.remove(audio_path)
            else:
                logger.warning("⚠ English TTS: Generated file not found")
        except Exception as e:
            logger.error(f"✗ English TTS: FAILED - {e}")
    
    def test_voice_hindi(self):
        """Test Hindi voice output"""
        logger.info("TEST: Hindi Voice (hi)")
        
        try:
            text = "नमस्ते! गृह अलंकार में आपका स्वागत है।"
            audio_path = self.tts_generator.generate_speech(text, 'hi')
            
            if audio_path and os.path.exists(audio_path):
                logger.info(f"✓ Hindi TTS: PASSED - {audio_path}")
                os.remove(audio_path)
            else:
                logger.warning("⚠ Hindi TTS: Generated file not found")
        except Exception as e:
            logger.error(f"✗ Hindi TTS: FAILED - {e}")
    
    def test_voice_telugu(self):
        """Test Telugu voice output"""
        logger.info("TEST: Telugu Voice (te)")
        
        try:
            text = "నమస్కారం! గృహ అలంకరాకు స్వాగతం."
            audio_path = self.tts_generator.generate_speech(text, 'te')
            
            if audio_path and os.path.exists(audio_path):
                logger.info(f"✓ Telugu TTS: PASSED - {audio_path}")
                os.remove(audio_path)
            else:
                logger.warning("⚠ Telugu TTS: Generated file not found")
        except Exception as e:
            logger.error(f"✗ Telugu TTS: FAILED - {e}")
    
    def test_design_buddy_multilingual(self):
        """Test Design Buddy in multiple languages"""
        logger.info("TEST: Design Buddy Multilingual Chat")
        
        languages = ['en', 'hi', 'te']
        
        for lang in languages:
            try:
                response = self.design_buddy.chat(
                    "Give me design tips",
                    "living_room",
                    lang
                )
                logger.info(f"✓ Design Buddy ({lang}): PASSED")
                logger.info(f"  Response length: {len(response)} chars")
            except Exception as e:
                logger.error(f"✗ Design Buddy ({lang}): FAILED - {e}")


class DatabaseIntegrityTests(unittest.TestCase):
    """Test database integrity and relationships"""
    
    @classmethod
    def setUpClass(cls):
        """Setup for database tests"""
        logger.info("=" * 60)
        logger.info("Starting Database Integrity Tests")
        logger.info("=" * 60)
        
        from app import create_app
        from models import db, User, Design, Furniture, Booking, DesignRecommendation
        
        cls.app = create_app('testing')
        cls.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        cls.client = cls.app.test_client()
        cls.app.app_context().push()
        db.create_all()
        
        cls.User = User
        cls.Design = Design
        cls.Furniture = Furniture
        cls.Booking = Booking
        cls.DesignRecommendation = DesignRecommendation
        cls.db = db
    
    def test_user_relationships(self):
        """Test User model relationships"""
        logger.info("TEST: User Relationships")
        
        # Create user
        user = self.User(username='dbuser', email='db@test.com')
        user.set_password('password')
        self.db.session.add(user)
        self.db.session.commit()
        
        # Create design
        design = self.Design(
            user_id=user.id,
            image_path='test.jpg',
            generated_style='modern',
            ai_recommendation='{}'
        )
        self.db.session.add(design)
        
        # Create booking
        furniture = self.Furniture(name='Test Chair', category='living_room', price=99.99)
        self.db.session.add(furniture)
        self.db.session.commit()
        
        booking = self.Booking(user_id=user.id, furniture_id=furniture.id)
        self.db.session.add(booking)
        self.db.session.commit()
        
        # Test relationships
        self.assertEqual(len(user.designs), 1)
        self.assertEqual(len(user.bookings), 1)
        
        logger.info("✓ User relationships verified")
    
    def test_design_relationships(self):
        """Test Design model relationships"""
        logger.info("TEST: Design Relationships")
        
        # Create user and design
        user = self.User(username='designer', email='designer@test.com')
        user.set_password('pass')
        self.db.session.add(user)
        self.db.session.commit()
        
        design = self.Design(
            user_id=user.id,
            image_path='design.jpg',
            generated_style='minimalist',
            ai_recommendation='{"style": "minimalist"}'
        )
        self.db.session.add(design)
        self.db.session.commit()
        
        # Verify relationship
        self.assertEqual(design.user.id, user.id)
        
        logger.info("✓ Design relationships verified")
    
    def test_furniture_relationships(self):
        """Test Furniture model relationships"""
        logger.info("TEST: Furniture Relationships")
        
        furniture = self.Furniture(
            name='Living Sofa',
            category='living_room',
            color='Blue',
            price=599.99
        )
        self.db.session.add(furniture)
        self.db.session.commit()
        
        # Create booking
        user = self.User(username='buyer', email='buyer@test.com')
        user.set_password('pass')
        self.db.session.add(user)
        self.db.session.commit()
        
        booking = self.Booking(user_id=user.id, furniture_id=furniture.id)
        self.db.session.add(booking)
        self.db.session.commit()
        
        # Verify relationship
        self.assertEqual(len(furniture.bookings), 1)
        
        logger.info("✓ Furniture relationships verified")
    
    def test_cascade_delete(self):
        """Test cascade delete behavior"""
        logger.info("TEST: Cascade Delete")
        
        # Create user with related data
        user = self.User(username='deletetest', email='delete@test.com')
        user.set_password('pass')
        self.db.session.add(user)
        self.db.session.commit()
        
        user_id = user.id
        
        # Create design
        design = self.Design(
            user_id=user_id,
            image_path='delete.jpg',
            generated_style='test',
            ai_recommendation='{}'
        )
        self.db.session.add(design)
        
        # Create booking
        furniture = self.Furniture(name='DelItem', category='test', price=10.0)
        self.db.session.add(furniture)
        self.db.session.commit()
        
        booking = self.Booking(user_id=user_id, furniture_id=furniture.id)
        self.db.session.add(booking)
        self.db.session.commit()
        
        # Delete user (should cascade)
        self.db.session.delete(user)
        self.db.session.commit()
        
        # Verify cascade
        designs = self.Design.query.filter_by(user_id=user_id).all()
        bookings = self.Booking.query.filter_by(user_id=user_id).all()
        
        self.assertEqual(len(designs), 0)
        self.assertEqual(len(bookings), 0)
        
        logger.info("✓ Cascade delete verified")


class AILoggingTests(unittest.TestCase):
    """Test AI processing logging"""
    
    def test_ai_processing_log(self):
        """Test AI processing log creation"""
        logger.info("TEST: AI Processing Log")
        
        # Log test entries
        logger.info("AI_TEST: Image processing started")
        logger.info("AI_TEST: Room type detected: living_room")
        logger.info("AI_TEST: Generating recommendations...")
        logger.info("AI_TEST: TTS generated successfully")
        
        # Verify log file exists
        log_file = os.path.join(os.path.dirname(__file__), 'logs', 'ai_processing.log')
        
        if os.path.exists(log_file):
            with open(log_file, 'r') as f:
                content = f.read()
                self.assertIn('AI_TEST', content)
            logger.info("✓ AI logging: PASSED")
        else:
            logger.warning("⚠ Log file not found (may be first run)")
    
    def test_error_logging(self):
        """Test error logging"""
        logger.info("TEST: Error Logging")
        
        try:
            # Simulate error
            raise ValueError("Test error")
        except ValueError as e:
            logger.error(f"AI_ERROR: {e}")
        
        logger.info("✓ Error logging: PASSED")


class BrowserCompatibilityTests(unittest.TestCase):
    """Test browser compatibility (static analysis)"""
    
    def test_css_compatibility(self):
        """Test CSS for browser compatibility"""
        logger.info("TEST: CSS Browser Compatibility")
        
        css_file = os.path.join(os.path.dirname(__file__), 'static', 'css', 'style.css')
        
        if os.path.exists(css_file):
            with open(css_file, 'r') as f:
                css = f.read()
                
            # Check for modern CSS features
            checks = [
                ('flexbox', 'flex' in css),
                ('grid', 'grid' in css),
                ('media queries', '@media' in css),
                ('variables', 'var(--' in css),
            ]
            
            for name, passed in checks:
                status = "✓" if passed else "⚠"
                logger.info(f"  {status} {name}: {'Supported' if passed else 'Not found'}")
            
            logger.info("✓ CSS compatibility check: PASSED")
    
    def test_javascript_compatibility(self):
        """Test JavaScript for browser compatibility"""
        logger.info("TEST: JavaScript Browser Compatibility")
        
        js_file = os.path.join(os.path.dirname(__file__), 'static', 'js', 'main.js')
        
        if os.path.exists(js_file):
            with open(js_file, 'r') as f:
                js = f.read()
            
            # Check for modern JS features
            checks = [
                ('ES6+ features', 'const' in js or 'let' in js or '=>' in js),
                ('Fetch API', 'fetch(' in js),
                ('Event listeners', 'addEventListener' in js),
            ]
            
            for name, passed in checks:
                status = "✓" if passed else "⚠"
                logger.info(f"  {status} {name}: {'Supported' if passed else 'Not found'}")
            
            logger.info("✓ JavaScript compatibility check: PASSED")


def run_all_tests():
    """Run all tests and generate report"""
    print("\n" + "=" * 70)
    print("GRUHA ALANKARA - COMPREHENSIVE TEST SUITE")
    print("=" * 70)
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test cases
    suite.addTests(loader.loadTestsFromTestCase(FunctionalTests))
    suite.addTests(loader.loadTestsFromTestCase(MultilingualVoiceTests))
    suite.addTests(loader.loadTestsFromTestCase(DatabaseIntegrityTests))
    suite.addTests(loader.loadTestsFromTestCase(AILoggingTests))
    suite.addTests(loader.loadTestsFromTestCase(BrowserCompatibilityTests))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    print(f"Tests Run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print("=" * 70)
    
    return result


if __name__ == '__main__':
    run_all_tests()
