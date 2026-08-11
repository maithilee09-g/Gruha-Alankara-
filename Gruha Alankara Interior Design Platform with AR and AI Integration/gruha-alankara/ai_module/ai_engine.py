"""
Gruha Alankara - AI Engine Module
LiteLLM-based AI for interior design recommendations

Author: College Project
Version: 1.1 (Fixed - Using stable models)
"""

import random
import json
import os
import logging
from datetime import datetime
from typing import Optional, Dict, Any

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Try to import LiteLLM
try:
    import litellm
    from litellm import acompletion, completion
    LITELLM_AVAILABLE = True
    # Set LiteLLM to raise exceptions on errors
    litellm.set_verbose = False
    litellm.drop_params = True
except ImportError:
    LITELLM_AVAILABLE = False
    logger.warning("LiteLLM not installed. Using fallback mode.")


class DesignAgent:
    """Design Agent for generating interior design recommendations"""

    def __init__(self):
        self.room_styles = {
            "bedroom": ["modern", "minimalist", "bohemian", "contemporary", "traditional"],
            "living_room": ["contemporary", "industrial", "scandinavian", "modern", "mid-century"],
            "kitchen": ["modern", "farmhouse", "minimalist", "industrial"],
            "bathroom": ["spa", "minimalist", "modern", "traditional"],
            "office": ["minimalist", "modern", "industrial", "contemporary"]
        }

        self.furniture = {
            "bedroom": ["Bed", "Wardrobe", "Night Lamp", "Dressing Table", "Bedside Table"],
            "living_room": ["Sofa", "Coffee Table", "TV Unit", "Bookshelf", "Side Table"],
            "kitchen": ["Cabinets", "Dining Table", "Bar Stool", "Kitchen Island"],
            "bathroom": ["Vanity", "Mirror", "Storage Cabinet", "Towel Rack"],
            "office": ["Desk", "Office Chair", "Bookshelf", "Filing Cabinet"]
        }

        self.color_palettes = {
            "modern": {"primary": "White/Gray", "accent": "Navy Blue", "description": "Clean whites with navy accents"},
            "minimalist": {"primary": "White", "accent": "Black", "description": "Monochromatic white with black details"},
            "bohemian": {"primary": "Earthy Tones", "accent": "Terracotta", "description": "Warm earth tones with colorful textiles"},
            "contemporary": {"primary": "Neutral", "accent": "Bold Colors", "description": "Neutral base with bold accent walls"},
            "industrial": {"primary": "Gray/Brown", "accent": "Copper", "description": "Exposed elements with industrial finishes"},
            "scandinavian": {"primary": "White", "accent": "Light Wood", "description": "Minimal white with natural wood"},
            "traditional": {"primary": "Rich Woods", "accent": "Gold", "description": "Classic furniture with ornate details"},
            "mid-century": {"primary": "Walnut", "accent": "Orange", "description": "Retro walnut with orange accents"},
            "farmhouse": {"primary": "White", "accent": "Natural Wood", "description": "Rustic white with reclaimed wood"},
            "spa": {"primary": "Soft White", "accent": "Green", "description": "Calming whites with natural greens"}
        }

    def generate_recommendations(self, room_type: str) -> str:
        """Generate design recommendations for a room type"""
        if room_type not in self.room_styles:
            room_type = "living_room"

        style = random.choice(self.room_styles[room_type])
        colors = self.color_palettes.get(style, self.color_palettes["modern"])

        result = {
            "room_type": room_type,
            "style": style,
            "recommended_furniture": self.furniture.get(room_type, self.furniture["living_room"]),
            "color_palette": colors,
            "generated_at": datetime.now().isoformat()
        }

        return json.dumps(result)


class RecommendationEngine:
    """AI-powered recommendation engine using LiteLLM"""

    # Stable model configuration - using gpt-4.1-mini as primary
    MODEL_CONFIG = {
        "primary_model": "gpt-4.1-mini",
        "fallback_model": "gpt-3.5-turbo",
        "provider": "openai",
        "temperature": 0.7,
        "max_tokens": 1000
    }

    def __init__(self):
        self.agent = DesignAgent()
        self._setup_litellm()

    def _setup_litellm(self):
        """Setup LiteLLM with stable configuration"""
        if not LITELLM_AVAILABLE:
            logger.warning("LiteLLM not available. Using fallback mode.")
            return

        # Configure LiteLLM
        try:
            # Set API key from environment or use a placeholder
            api_key = os.environ.get('OPENAI_API_KEY', '')
            if api_key:
                os.environ['OPENAI_API_KEY'] = api_key
            
            # Use OpenAI as the provider (stable)
            litellm.provider = "openai"
            
            logger.info(f"LiteLLM configured with model: {self.MODEL_CONFIG['primary_model']}")
        except Exception as e:
            logger.error(f"Error setting up LiteLLM: {e}")

    def _get_llm_response(self, prompt: str, room_type: str = "living_room") -> Optional[str]:
        """Get response from LLM using LiteLLM"""
        if not LITELLM_AVAILABLE:
            return self._fallback_response(prompt, room_type)

        try:
            # Build the messages in correct format
            messages = [
                {
                    "role": "system",
                    "content": "You are an expert interior design assistant for Gruha Alankara. Provide helpful, creative design recommendations for homes. Keep responses concise and practical."
                },
                {
                    "role": "user", 
                    "content": prompt
                }
            ]

            # Use the primary model (gpt-4.1-mini)
            model = f"{self.MODEL_CONFIG['provider']}/{self.MODEL_CONFIG['primary_model']}"
            
            logger.info(f"Calling LiteLLM with model: {model}")

            # Make the API call
            response = completion(
                model=model,
                messages=messages,
                temperature=self.MODEL_CONFIG['temperature'],
                max_tokens=self.MODEL_CONFIG['max_tokens']
            )

            # Extract the response content
            if response and hasattr(response, 'choices'):
                return response.choices[0].message.content

            return None

        except Exception as e:
            logger.error(f"Primary model error: {e}")
            # Try fallback model
            return self._get_fallback_response(prompt, room_type)

    def _get_fallback_response(self, prompt: str, room_type: str) -> Optional[str]:
        """Try fallback model if primary fails"""
        if not LITELLM_AVAILABLE:
            return self._fallback_response(prompt, room_type)

        try:
            fallback_model = f"{self.MODEL_CONFIG['provider']}/{self.MODEL_CONFIG['fallback_model']}"
            logger.info(f"Trying fallback model: {fallback_model}")

            messages = [
                {
                    "role": "system",
                    "content": "You are an expert interior design assistant for Gruha Alankara."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]

            response = completion(
                model=fallback_model,
                messages=messages,
                temperature=0.7,
                max_tokens=800
            )

            if response and hasattr(response, 'choices'):
                return response.choices[0].message.content

        except Exception as e:
            logger.error(f"Fallback model error: {e}")

        # Ultimate fallback to rule-based
        return self._fallback_response(prompt, room_type)

    def _fallback_response(self, prompt: str, room_type: str) -> str:
        """Fallback to rule-based response when LLM unavailable"""
        logger.info("Using fallback rule-based response")
        
        recommendations = self.agent.generate_recommendations(room_type)
        data = json.loads(recommendations)
        
        response = f"Based on your request for {room_type}, I recommend a {data['style']} style. "
        response += f"The color palette includes {data['color_palette']['description']}. "
        response += f"Recommended furniture: {', '.join(data['recommended_furniture'][:3])}."
        
        return response

    def generate_ai_recommendations(self, room_type: str, user_preferences: str = "") -> Dict[str, Any]:
        """Generate AI-powered recommendations with LLM"""
        
        # First get rule-based recommendations
        base_recommendations = json.loads(self.agent.generate_recommendations(room_type))
        
        # Try to enhance with LLM
        prompt = f"Provide design advice for a {room_type}. "
        if user_preferences:
            prompt += f"User preferences: {user_preferences}. "
        prompt += "Give practical tips on furniture placement, color scheme, and lighting."
        
        llm_response = self._get_llm_response(prompt, room_type)
        
        if llm_response:
            return {
                "success": True,
                "room_type": room_type,
                "style": base_recommendations["style"],
                "furniture": base_recommendations["recommended_furniture"],
                "color_palette": base_recommendations["color_palette"],
                "ai_advice": llm_response,
                "generated_at": datetime.now().isoformat()
            }
        else:
            # Return base recommendations if LLM fails
            return {
                "success": False,
                "room_type": room_type,
                "style": base_recommendations["style"],
                "furniture": base_recommendations["recommended_furniture"],
                "color_palette": base_recommendations["color_palette"],
                "ai_advice": self._fallback_response(prompt, room_type),
                "generated_at": datetime.now().isoformat()
            }

    def generate_full_recommendations(self, room_type: str) -> Dict[str, Any]:
        """Generate complete recommendations (backward compatible method)"""
        
        result = self.generate_ai_recommendations(room_type)
        
        # Also return as JSON string for backward compatibility
        result["recommendations_json"] = json.dumps({
            "room_type": result["room_type"],
            "style": result["style"],
            "recommended_furniture": result["furniture"],
            "color_palette": result["color_palette"],
            "generated_at": result["generated_at"]
        })
        
        return result


# Backward compatibility - keep the original method working
def get_recommendation_engine() -> RecommendationEngine:
    """Get a recommendation engine instance"""
    return RecommendationEngine()

