"""
Gruha Alankara - TTS Generator Module
Text-to-Speech service using gTTS for multilingual audio output

Author: College Project
Version: 1.0
"""

import os
import uuid
from typing import Optional, Dict, List, Union
from datetime import datetime

# Try to import gTTS
try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False
    print("Warning: gTTS not available. TTS functionality will be limited.")


class TTSGenerator:
    """
    Text-to-Speech generator using Google Text-to-Speech (gTTS)
    Supports multiple languages for multilingual responses
    """
    
    # Supported languages
    SUPPORTED_LANGUAGES = {
        'en': 'English',
        'hi': 'Hindi',
        'te': 'Telugu',
        'ta': 'Tamil',
        'kn': 'Kannada',
        'ml': 'Malayalam',
        'fr': 'French',
        'de': 'German',
        'es': 'Spanish',
        'zh': 'Chinese'
    }
    
    # Default language
    DEFAULT_LANGUAGE = 'en'
    
    def __init__(self, output_dir: str = None, default_language: str = 'en'):
        """
        Initialize TTS Generator
        
        Args:
            output_dir: Directory to save audio files
            default_language: Default language for TTS
        """
        self.output_dir = output_dir or os.path.join(
            os.path.dirname(os.path.dirname(__file__)), 
            'static', 'audio'
        )
        self.default_language = default_language
        
        # Ensure output directory exists
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Initialize gTTS if available
        if not GTTS_AVAILABLE:
            print("Warning: gTTS library not installed. Install with: pip install gTTS")
    
    def generate_speech(
        self, 
        text: str, 
        language: str = None, 
        output_filename: str = None,
        slow: bool = False
    ) -> Optional[str]:
        """
        Generate speech from text
        
        Args:
            text: Text to convert to speech
            language: Language code (e.g., 'en', 'hi', 'te')
            output_filename: Custom output filename (optional)
            slow: Whether to speak slowly
            
        Returns:
            Path to generated audio file, or None if failed
        """
        if not GTTS_AVAILABLE:
            print("Error: gTTS is not available")
            return None
        
        if not text:
            print("Error: No text provided")
            return None
        
        # Use default language if not specified
        language = language or self.default_language
        
        # Validate language
        if language not in self.SUPPORTED_LANGUAGES:
            print(f"Warning: Language '{language}' not fully supported, using 'en'")
            language = 'en'
        
        # Generate filename if not provided
        if not output_filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            unique_id = uuid.uuid4().hex[:6]
            output_filename = f"tts_{timestamp}_{unique_id}.mp3"
        
        # Ensure .mp3 extension
        if not output_filename.endswith('.mp3'):
            output_filename += '.mp3'
        
        # Full output path
        output_path = os.path.join(self.output_dir, output_filename)
        
        try:
            # Generate speech
            tts = gTTS(text=text, lang=language, slow=slow)
            tts.save(output_path)
            
            print(f"TTS generated successfully: {output_path}")
            return output_path
            
        except Exception as e:
            print(f"Error generating TTS: {e}")
            return None
    
    def generate_recommendation_speech(
        self, 
        recommendations: Union[str, Dict], 
        room_type: str = None,
        language: str = None,
        include_intro: bool = True
    ) -> Optional[str]:
        """
        Generate speech from design recommendations
        
        Args:
            recommendations: Recommendations dict or JSON string
            room_type: Type of room
            language: Language for speech
            include_intro: Whether to include introduction
            
        Returns:
            Path to generated audio file
        """
        # Parse recommendations if string
        if isinstance(recommendations, str):
            try:
                import json
                recommendations = json.loads(recommendations)
            except:
                recommendations = {}
        
        if not isinstance(recommendations, dict):
            recommendations = {}
        
        # Build speech text
        speech_parts = []
        
        if include_intro:
            intro_text = self._get_intro_text(room_type, language)
            speech_parts.append(intro_text)
        
        # Add style recommendation
        if 'style' in recommendations:
            style_text = self._get_style_text(recommendations['style'], language)
            speech_parts.append(style_text)
        
        # Add color palette
        if 'color_palette' in recommendations:
            color_text = self._get_color_text(recommendations['color_palette'], language)
            speech_parts.append(color_text)
        
        # Add furniture recommendations
        if 'recommended_furniture' in recommendations:
            furniture_text = self._get_furniture_text(
                recommendations['recommended_furniture'], 
                language
            )
            speech_parts.append(furniture_text)
        
        # Add layout suggestions
        if 'layout_suggestions' in recommendations:
            layout_text = self._get_layout_text(
                recommendations['layout_suggestions'], 
                language
            )
            speech_parts.append(layout_text)
        
        # Add design tips
        if 'design_tips' in recommendations:
            tips_text = self._get_tips_text(recommendations['design_tips'], language)
            speech_parts.append(tips_text)
        
        # Combine all parts
        full_text = " ".join(speech_parts)
        
        # Generate speech
        return self.generate_speech(full_text, language)
    
    def _get_intro_text(self, room_type: str = None, language: str = 'en') -> str:
        """Get introduction text"""
        intros = {
            'en': "Welcome to Gruha Alankara! I've analyzed your room and prepared personalized design recommendations.",
            'hi': "गृह अलंकार में आपका स्वागत है! मैंने आपके कमरे का विश्लेषण किया है और व्यक्तिगत डिज़ाइन सिफारिशें तैयार की हैं।",
            'te': "గృహ అలంకరాకు స్వాగతం! మీ గదిని విశ్లేషించి, వ్యక్తిగత డిజైన్‌లు సిద్ధం చేశాను."
        }
        return intros.get(language, intros['en'])
    
    def _get_style_text(self, style: str, language: str = 'en') -> str:
        """Get style recommendation text"""
        texts = {
            'en': f"I recommend a {style} style for your space. This style creates a beautiful and functional atmosphere.",
            'hi': f"मैं आपकी जगह के लिए {style} शैली की सिफारिश करता हूं। यह शैలी एक सुंदर और कार्यात्मक माहौल बनाती है।",
            'te': f"మీకు {style} శైలి సిఫార్సు చేస్తున్నాయి. ఈ శైలి అందమైన వాతావరణం కల్పిస్తుంది."
        }
        return texts.get(language, texts['en'])
    
    def _get_color_text(self, colors: List[str], language: str = 'en') -> str:
        """Get color palette text"""
        if not colors:
            return ""
        
        colors_str = ", ".join(colors[:3])
        
        texts = {
            'en': f"The recommended color palette includes {colors_str}. These colors work beautifully together.",
            'hi': f"सुझाए गए रंग पैलेट में {colors_str} शामिल हैं। ये रंग एक साथ सुंदर दिखते हैं।",
            'te': f"సిఫార్సు చేసిన రంగు {colors_str}. ఈ రంగులు బాగా పోలు ఉంటాయి."
        }
        return texts.get(language, texts['en'])
    
    def _get_furniture_text(self, furniture: List[str], language: str = 'en') -> str:
        """Get furniture recommendation text"""
        if not furniture:
            return ""
        
        furniture_str = ", ".join([f.replace('_', ' ').title() for f in furniture[:3]])
        
        texts = {
            'en': f"Consider adding {furniture_str} to enhance your space. These pieces complement the style perfectly.",
            'hi': f"अपनी जगह को बेहतर बनाने के लिए {furniture_str} जोड़ने पर विचार करें।",
            'te': f"మీ ప్రదేశాన్ని మెరుగుపరచడానకి {furniture_str} జత చేయడం గుర్తుంచుకోండి."
        }
        return texts.get(language, texts['en'])
    
    def _get_layout_text(self, layout: List[str], language: str = 'en') -> str:
        """Get layout suggestion text"""
        if not layout:
            return ""
        
        tip = layout[0] if layout else ""
        
        texts = {
            'en': f"For the layout, consider {tip}.",
            'hi': f"लेआउट के लिए, {tip} पर विचार करें।",
            'te': f"లేఅ웃్‌కు, {tip} గుర్తుంచుకోండి."
        }
        return texts.get(language, texts['en'])
    
    def _get_tips_text(self, tips: List[str], language: str = 'en') -> str:
        """Get design tips text"""
        if not tips:
            return ""
        
        tip = tips[0] if tips else ""
        
        texts = {
            'en': f"Design tip: {tip}",
            'hi': f"डिज़ाइन टिप: {tip}",
            'te': f" డిజైన్: {tip}"
        }
        return texts.get(language, texts['en'])
    
    def generate_multilingual_speech(
        self, 
        text: str, 
        languages: List[str] = None
    ) -> Dict[str, str]:
        """
        Generate speech in multiple languages
        
        Args:
            text: Text to convert
            languages: List of language codes
            
        Returns:
            Dictionary mapping language codes to audio file paths
        """
        if languages is None:
            languages = ['en', 'hi', 'te']
        
        results = {}
        
        for lang in languages:
            filename = f"multilang_{lang}_{uuid.uuid4().hex[:6]}.mp3"
            output_path = self.generate_speech(text, lang, filename)
            
            if output_path:
                results[lang] = output_path
        
        return results
    
    def delete_audio(self, filename: str) -> bool:
        """
        Delete an audio file
        
        Args:
            filename: Name of the audio file
            
        Returns:
            True if deleted successfully
        """
        # Ensure safe filename
        filename = os.path.basename(filename)
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
                return True
        except Exception as e:
            print(f"Error deleting audio: {e}")
        
        return False
    
    def get_audio_info(self, filename: str) -> Optional[Dict]:
        """
        Get information about an audio file
        
        Args:
            filename: Name of the audio file
            
        Returns:
            Dictionary with audio file info
        """
        filename = os.path.basename(filename)
        filepath = os.path.join(self.output_dir, filename)
        
        if not os.path.exists(filepath):
            return None
        
        try:
            stat = os.stat(filepath)
            return {
                'filename': filename,
                'size': stat.st_size,
                'created': datetime.fromtimestamp(stat.st_ctime).isoformat(),
                'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                'path': filepath
            }
        except Exception as e:
            print(f"Error getting audio info: {e}")
            return None


def generate_quick_tts(text: str, output_dir: str = None, language: str = 'en') -> Optional[str]:
    """
    Quick TTS generation function
    
    Args:
        text: Text to convert
        output_dir: Output directory
        language: Language code
        
    Returns:
        Path to audio file
    """
    generator = TTSGenerator(output_dir=output_dir, default_language=language)
    return generator.generate_speech(text)


if __name__ == "__main__":
    # Test TTS
    print("Testing TTS Generator...")
    
    generator = TTSGenerator()
    
    # Test basic TTS
    test_text = "Welcome to Gruha Alankara! Your interior design assistant."
    audio_path = generator.generate_speech(test_text, 'en')
    
    if audio_path:
        print(f"Generated: {audio_path}")
        print(f"Info: {generator.get_audio_info(os.path.basename(audio_path))}")

