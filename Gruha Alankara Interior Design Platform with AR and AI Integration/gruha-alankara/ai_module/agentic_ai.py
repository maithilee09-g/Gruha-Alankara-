"""
Gruha Alankara - Agentic AI Module
LangChain-based Design Buddy for intelligent interior design assistance

Author: College Project
Version: 1.0
"""

import json
import random
import os
from typing import Dict, List, Optional, Any, Union
from datetime import datetime

# Try to import LangChain
LANGCHAIN_AVAILABLE = False
try:
    from langchain.chains import LLMChain
    from langchain.prompts import PromptTemplate
    from langchain.schema import HumanMessage, SystemMessage
    from langchain_community.llms import OpenAI, HuggingFaceHub
    LANGCHAIN_AVAILABLE = True
except ImportError:
    try:
        from langchain import LLMChain, PromptTemplate
        LANGCHAIN_AVAILABLE = True
    except ImportError:
        print("LangChain not available. Using enhanced rule-based agent.")


class DesignBuddy:
    """
    Design Buddy - Agentic AI System
    Provides intelligent interior design assistance with LangChain
    """
    
    # Initialize DesignBuddy
    def __init__(self):
        """Initialize Design Buddy with LangChain or fallback"""
        self.llm = None
        self.chain = None
        self.use_langchain = LANGCHAIN_AVAILABLE
        
        if self.use_langchain:
            try:
                self._setup_langchain()
            except Exception as e:
                print(f"LangChain setup failed: {e}")
                self.use_langchain = False
    
    def _setup_langchain(self):
        """Setup LangChain with LLM"""
        try:
            # Try to setup with OpenAI or HuggingFace
            template = """You are Design Buddy, an expert interior design assistant.
            
Room Type: {room_type}
User Question: {user_message}

Provide helpful, friendly advice about interior design. Consider:
- Color schemes and palettes
- Furniture placement and selection
- Lighting suggestions
- Style recommendations (modern, minimalist, bohemian, traditional, etc.)
- Budget-friendly tips

Respond in a helpful and informative manner."""
            
            prompt = PromptTemplate(
                template=template,
                input_variables=["room_type", "user_message"]
            )
            
            # Try to initialize with a free LLM option
            try:
                self.llm = HuggingFaceHub(repo_id="google/flan-t5-base", model_kwargs={"temperature": 0.5})
                self.chain = LLMChain(llm=self.llm, prompt=prompt)
            except Exception as e:
                print(f"HuggingFaceHub not available: {e}")
                # Fallback - will use rule-based
                self.use_langchain = False
                return
                
        except Exception as e:
            print(f"LangChain setup error: {e}")
            self.use_langchain = False
    
    # Multilingual translations
    TRANSLATIONS = {
        'en': {
            'welcome': "Welcome! I'm Design Buddy, your interior design assistant.",
            'analyzing': "Analyzing your room...",
            'recommendations': "Here are your design recommendations:",
            'room_detected': "I've detected this is a {room_type}.",
            'style_recommended': "I recommend a {style} style for this space.",
            'furniture_tip': "Consider adding {furniture} to enhance this space.",
            'layout_tip': "For the layout, consider {tip}.",
            'color_tip': "The color palette includes {colors}.",
            'general_tip': "Always mix textures and add personal touches!",
            'multilingual_note': "I can respond in English, Hindi, and Telugu.",
            'ask_help': "How can I help you design your space today?"
        },
        'hi': {
            'welcome': "नमस्ते! मैं डिज़ाइन बडी हूं, आपका इंटीरियर डिज़ाइन सहायक।",
            'analyzing': "आपके कमरे का विश्लेषण हो रहा है...",
            'recommendations': "यहां आपकी डिज़ाइन सिफारिशें हैं:",
            'room_detected': "मैंने पता लगाया है कि यह एक {room_type} है।",
            'style_recommended': "मैं इस स्थान के लिए {style} शैली की सिफारिश करता हूं।",
            'furniture_tip': "इस स्थान को बेहतर बनाने के लिए {furniture} जोड़ने पर विचार करें।",
            'layout_tip': "लेआउट के लिए, {tip} पर विचार करें।",
            'color_tip': "रंग पैलेट में {colors} शामिल हैं।",
            'general_tip': "हमेशा बनावट को मिलाएं और व्यक्तिगत स्पर्श जोड़ें!",
            'multilingual_note': "मैं हिंदी और तेलुगु में भी जवाब दे सकता हूं।",
            'ask_help': "आज मैं आपकी जगह को कैसे डिज़ाइन करने में मदद कर सकता हूं?"
        },
        'te': {
            'welcome': "నమస్కారం! నేను డిజైన్ బడ్డీ, మీ ఇంటిరియర్ డిజైన్‌లో సహాయకుడైన.",
            'analyzing': "మీ గదిని విశ్లేషిస్తున్నాము...",
            'recommendations': "ఇక్కడ మీ డిజైన్ recommendations ఉన్నాయి:",
            'room_detected': "ఇది {room_type} అని గుర్తించాను.",
            'style_recommended': "ఈ స్థలానికి {style} శైలి సిఫార్సు చేస్తున్నాను.",
            'furniture_tip': "ఈ ప్రదేశాన్ని మెరుగుపరచడానికి {furniture} జత చేయడం గుర్తుంచుకోండి.",
            'layout_tip': "లేఅ웃్‌కు, {tip} గుర్తుంచుకోండి.",
            'color_tip': "రంగు పెలెట్‌లో {colors} ఉన్నాయి.",
            'general_tip': "ఎల్లప్పుడూ టెక్చర్‌లను మిశ్రలాము మరియు వ్యక్తిగత స్పర్శలు జత చేద్దా!",
            'multilingual_note': "నేను టెలుగు మరియు హిందీలో కూడా సమాధానం ఇవ్వగలను.",
            'ask_help': "ఈరోజు నేను మీ ఇల్లాను ఎలా డిజైన్ చేయటంలో సహాయం చేయగలను?"
        }
    }
    
    # Design knowledge base
    DESIGN_TIPS = {
        'modern': [
            'Use clean lines and minimal furniture',
            'Choose neutral colors with bold accents',
            'Incorporate metal and glass materials',
            'Keep spaces open and uncluttered'
        ],
        'minimalist': [
            'Less is more - declutter your space',
            'Use a limited color palette',
            'Focus on functionality',
            'Add plants for natural warmth'
        ],
        'traditional': [
            'Use classic furniture silhouettes',
            'Incorporate rich, warm colors',
            'Add decorative moldings and trim',
            'Layer textures and patterns'
        ],
        'bohemian': [
            'Mix and match patterns freely',
            'Add eclectic furniture pieces',
            'Incorporate plants and natural elements',
            'Use vibrant, global-inspired colors'
        ],
        'contemporary': [
            'Focus on sleek, modern lines',
            'Use monochromatic color schemes',
            'Incorporate technology seamlessly',
            'Create open, airy spaces'
        ]
    }
    
    FURNITURE_RECOMMENDATIONS = {
        'bedroom': ['King/Queen bed', 'Nightstands', 'Dresser', 'Wardrobe', 'Reading lamp', 'Area rug'],
        'living_room': ['Sofa set', 'Coffee table', 'TV unit', 'Bookshelf', 'Floor lamp', 'Accent chairs'],
        'kitchen': ['Dining table', 'Kitchen island', 'Bar stools', 'Pendant lights', 'Cabinetry'],
        'bathroom': ['Vanity mirror', 'Towel rack', 'Shower curtain', 'Bath mat', 'Storage cabinets'],
        'office': ['Desk', 'Ergonomic chair', 'Bookshelf', 'Desk lamp', 'Filing cabinet']
    }
    
    def chat(self, user_message: str, room_type: str = 'living_room', language: str = 'en') -> str:
        """
        Process user message and return design advice
        
        Args:
            user_message: The user's question or message
            room_type: The type of room being designed
            language: Language code (en, hi, te)
            
        Returns:
            str: Response message
        """
        # Try LangChain first if available
        if self.use_langchain and self.chain:
            try:
                response = self.chain.run(room_type=room_type, user_message=user_message)
                return response
            except Exception as e:
                print(f"LangChain error: {e}")
        
        # Fallback to rule-based response
        return self._rule_based_response(user_message, room_type, language)
    
    def _rule_based_response(self, user_message: str, room_type: str, language: str) -> str:
        """Generate rule-based response"""
        user_message_lower = user_message.lower()
        
        # Get translation
        trans = self.TRANSLATIONS.get(language, self.TRANSLATIONS['en'])
        
        # Welcome message
        if any(word in user_message_lower for word in ['hello', 'hi', 'hey', 'namaste', 'namaskar']):
            return trans['welcome'] + " " + trans['ask_help']
        
        # Help request
        if any(word in user_message_lower for word in ['help', 'suggest', 'recommend', 'advice']):
            return self._generate_design_advice(room_type, trans)
        
        # Color question
        if any(word in user_message_lower for word in ['color', 'paint', 'palette', 'rang']):
            return self._generate_color_advice(room_type, trans)
        
        # Furniture question
        if any(word in user_message_lower for word in ['furniture', 'furnish', 'table', 'chair', 'sofa', 'bed']):
            return self._generate_furniture_advice(room_type, trans)
        
        # Layout question
        if any(word in user_message_lower for word in ['layout', 'arrange', 'placement', 'space']):
            return self._generate_layout_advice(room_type, trans)
        
        # Style question
        if any(word in user_message_lower for word in ['style', 'theme', 'look']):
            return self._generate_style_advice(room_type, trans)
        
        # Default response
        return self._generate_design_advice(room_type, trans)
    
    def _generate_design_advice(self, room_type: str, trans: dict) -> str:
        """Generate general design advice"""
        style = random.choice(['modern', 'minimalist', 'bohemian', 'traditional', 'contemporary'])
        tips = random.sample(self.DESIGN_TIPS.get(style, self.DESIGN_TIPS['modern']), 2)
        
        furniture = self.FURNITURE_RECOMMENDATIONS.get(room_type, self.FURNITURE_RECOMMENDATIONS['living_room'])
        
        response = trans['recommendations'] + "\n\n"
        response += trans['room_detected'].format(room_type=room_type.replace('_', ' ').title()) + "\n\n"
        response += trans['style_recommended'].format(style=style) + "\n\n"
        response += "Design Tips:\n"
        for tip in tips:
            response += f"• {tip}\n"
        response += f"\nRecommended Furniture: {', '.join(furniture[:4])}\n"
        response += f"\n{trans['general_tip']}"
        
        return response
    
    def _generate_color_advice(self, room_type: str, trans: dict) -> str:
        """Generate color advice"""
        color_schemes = {
            'bedroom': 'Soft blues, warm neutrals, and calming greens',
            'living_room': 'Neutral bases with bold accent colors',
            'kitchen': 'Clean whites, warm woods, and vibrant accents',
            'bathroom': 'Light blues, crisp whites, and spa-like neutrals',
            'office': 'Professional grays, whites, and calming blues'
        }
        
        colors = color_schemes.get(room_type, color_schemes['living_room'])
        
        response = trans['color_tip'].format(colors=colors) + "\n\n"
        response += "Color Tips:\n"
        response += "• Use lighter colors for smaller spaces\n"
        response += "• Add accent colors through accessories\n"
        response += "• Consider natural light when choosing colors\n"
        response += f"\n{trans['general_tip']}"
        
        return response
    
    def _generate_furniture_advice(self, room_type: str, trans: dict) -> str:
        """Generate furniture advice"""
        furniture = self.FURNITURE_RECOMMENDATIONS.get(room_type, 
            self.FURNITURE_RECOMMENDATIONS['living_room'])
        
        response = f"Recommended furniture for your {room_type.replace('_', ' ')}:\n\n"
        for item in furniture:
            response += f"• {item}\n"
        
        response += "\nFurniture Tips:\n"
        response += "• Measure your space before buying\n"
        response += "• Consider traffic flow\n"
        response += "• Mix different textures for visual interest\n"
        response += "• Choose quality over quantity\n"
        
        return response
    
    def _generate_layout_advice(self, room_type: str, trans: dict) -> str:
        """Generate layout advice"""
        layout_tips = {
            'bedroom': [
                'Place bed against solid wall for stability',
                'Leave walking space on both sides',
                'Position dresser near closet for convenience'
            ],
            'living_room': [
                'Create conversation areas',
                'Leave clear walking paths',
                'Position furniture for TV viewing if needed'
            ],
            'kitchen': [
                'Follow the work triangle (sink, stove, refrigerator)',
                'Keep counter space near stove',
                'Position dining area nearby'
            ],
            'office': [
                'Place desk near window for natural light',
                'Keep frequently used items within reach',
                'Create a clear work zone'
            ]
        }
        
        tips = layout_tips.get(room_type, layout_tips['living_room'])
        
        response = trans['layout_tip'].format(tip='following these guidelines') + "\n\n"
        response += "Layout Tips:\n"
        for tip in tips:
            response += f"• {tip}\n"
        
        return response
    
    def _generate_style_advice(self, room_type: str, trans: dict) -> str:
        """Generate style advice"""
        styles = ['modern', 'minimalist', 'traditional', 'bohemian', 'contemporary']
        style = random.choice(styles)
        tips = self.DESIGN_TIPS.get(style, self.DESIGN_TIPS['modern'])
        
        response = trans['style_recommended'].format(style=style) + "\n\n"
        response += f"{style.title()} Style Features:\n"
        for tip in tips:
            response += f"• {tip}\n"
        
        return response
    
    def get_welcome_message(self, language: str = 'en') -> str:
        """Get welcome message"""
        trans = self.TRANSLATIONS.get(language, self.TRANSLATIONS['en'])
        return trans['welcome'] + " " + trans['ask_help']
    
    def analyze_room(self, room_type: str, language: str = 'en') -> Dict:
        """Analyze room and return recommendations"""
        trans = self.TRANSLATIONS.get(language, self.TRANSLATIONS['en'])
        
        style = random.choice(['modern', 'minimalist', 'bohemian', 'traditional'])
        furniture = self.FURNITURE_RECOMMENDATIONS.get(room_type, 
            self.FURNITURE_RECOMMENDATIONS['living_room'])
        
        return {
            'room_type': room_type,
            'recommended_style': style,
            'furniture': furniture[:5],
            'tips': self.DESIGN_TIPS.get(style, [])[:3],
            'message': trans['room_detected'].format(room_type=room_type)
        }


# For testing
if __name__ == '__main__':
    # Test the DesignBuddy
    buddy = DesignBuddy()
    
    print("Testing DesignBuddy...")
    print("-" * 50)
    
    # Test chat
    response = buddy.chat("What colors should I use for my bedroom?", "bedroom", "en")
    print(f"Chat Response: {response}")
    
    print("-" * 50)
    
    # Test welcome message
    welcome = buddy.get_welcome_message("en")
    print(f"Welcome Message: {welcome}")
    
    print("-" * 50)
    
    # Test room analysis
    analysis = buddy.analyze_room("living_room", "en")
    print(f"Room Analysis: {json.dumps(analysis, indent=2)}")
    
    print("-" * 50)
    print("DesignBuddy test completed!")

