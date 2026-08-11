# Gruha Alankara - Interior Design Platform with AR and AI Integration

A comprehensive interior design platform with AI-powered room analysis, design recommendations, and multilingual voice assistant.

## Features

- **AI Room Analysis**: Upload room images and get intelligent design recommendations
- **Design Buddy**: Multilingual AI assistant (English, Hindi, Telugu)
- **Text-to-Speech**: Voice output for design recommendations
- **Furniture Catalog**: Browse and book furniture items
- **User Management**: Registration, login, and personal dashboard

## Technology Stack

- **Backend**: Flask (Python)
- **AI/ML**: PyTorch, Transformers, LangChain, Pillow
- **Database**: SQLite with SQLAlchemy
- **TTS**: gTTS (Google Text-to-Speech)

## Installation

### Prerequisites

- Python 3.8+
- pip

### Setup

```bash
# Navigate to project directory
cd gruha-alankara

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Running the Application

```bash
# Start Flask server (debug mode enabled)
python app.py
```

The application will run at: **http://127.0.0.1:5000**

## Running Tests

```bash
# Run comprehensive test suite
python test_app.py
```

### Test Coverage

- ✅ User registration
- ✅ User login
- ✅ Camera image capture
- ✅ Image upload
- ✅ AI design recommendation
- ✅ Furniture booking
- ✅ Multilingual voice (English, Hindi, Telugu)
- ✅ Database integrity
- ✅ Browser compatibility

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/ai/analyze` | POST | Analyze room image |
| `/api/ai/chat` | POST | Chat with Design Buddy |
| `/api/ai/tts` | POST | Generate TTS audio |

### Example API Usage

```bash
# Analyze room
curl -X POST http://127.0.0.1:5000/api/ai/analyze \
  -H "Content-Type: application/json" \
  -d '{"room_type": "living_room"}'

# Chat with Design Buddy
curl -X POST http://127.0.0.1:5000/api/ai/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Give me tips", "language": "en"}'

# Generate TTS
curl -X POST http://127.0.0.1:5000/api/ai/tts \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello", "language": "en"}'
```

## Browser Compatibility

The application is compatible with:
- ✅ Chrome (latest)
- ✅ Firefox (latest)
- ✅ Safari (latest)
- ✅ Mobile browsers (iOS/Android)

## Project Structure

```
gruha-alankara/
├── app.py                 # Main Flask application
├── config.py              # Configuration settings
├── models.py              # Database models
├── test_app.py            # Test suite
├── requirements.txt       # Python dependencies
├── ai_module/
│   ├── __init__.py       # Module exports
│   ├── ai_engine.py      # Design recommendation engine
│   ├── ai_model.py       # Transformers room classifier
│   ├── agentic_ai.py     # Design Buddy agent
│   ├── image_processor.py # Image processing
│   └── tts_generator.py  # Text-to-speech
├── static/
│   ├── css/              # Stylesheets
│   ├── js/               # JavaScript
│   ├── uploads/          # User uploads
│   └── audio/            # TTS audio files
├── templates/            # HTML templates
└── database/             # SQLite database
```

## Multilingual Support

Design Buddy supports:
- English (en)
- Hindi (hi)
- Telugu (te)

## Logging

AI processing logs are stored in:
```
gruha-alankara/logs/ai_processing.log
```

## License

College Project - 2024

