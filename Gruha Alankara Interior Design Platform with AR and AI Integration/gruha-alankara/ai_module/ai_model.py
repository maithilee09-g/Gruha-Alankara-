"""
Gruha Alankara - AI Model Module
Transformers-based room classification using PyTorch and HuggingFace

Author: College Project
Version: 1.0
"""

import os
import torch
import numpy as np
from typing import Dict, List, Tuple, Optional, Union
from PIL import Image

# Try to import transformers
try:
    from transformers import (
        AutoImageProcessor, 
        AutoModelForImageClassification,
        AutoModel,
        ViTImageProcessor
    )
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    print("Warning: Transformers not available. Using fallback classifier.")


class RoomClassifier:
    """
    Deep learning room type classifier using Transformers
    Uses a pre-trained vision model for image classification
    """
    
    # Room type labels for interior design
    ROOM_LABELS = [
        'bedroom', 'living_room', 'kitchen', 
        'bathroom', 'office', 'dining_room',
        'garage', 'garden', 'balcony', 'hallway'
    ]
    
    # Primary room types for simpler classification
    PRIMARY_ROOMS = ['bedroom', 'living_room', 'kitchen', 'office']
    
    def __init__(self, model_name: str = "google/vit-base-patch16-224"):
        """
        Initialize the room classifier
        
        Args:
            model_name: HuggingFace model name for image classification
        """
        self.model_name = model_name
        self.processor = None
        self.model = None
        self.device = None
        self.is_loaded = False
        
        # Try to load the model
        if TRANSFORMERS_AVAILABLE:
            self._load_model()
    
    def _load_model(self):
        """Load the pre-trained model and processor"""
        try:
            # Set device
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
            print(f"Using device: {self.device}")
            
            # Load processor
            self.processor = ViTImageProcessor.from_pretrained(self.model_name)
            print(f"Loaded processor: {self.model_name}")
            
            # Load model - using a more general image classification model
            # that can be fine-tuned for room detection
            self.model = AutoModelForImageClassification.from_pretrained(
                self.model_name,
                num_labels=len(self.ROOM_LABELS),
                ignore_mismatched_sizes=True
            )
            self.model.to(self.device)
            self.model.eval()
            self.is_loaded = True
            print("Transformers model loaded successfully!")
            
        except Exception as e:
            print(f"Error loading model: {e}")
            print("Falling back to rule-based classification")
            self.is_loaded = False
    
    def classify_room(self, image: Union[str, Image.Image]) -> Tuple[str, float]:
        """
        Classify the room type from an image
        
        Args:
            image: PIL Image or path to image file
            
        Returns:
            Tuple of (room_type, confidence)
        """
        if not self.is_loaded or self.processor is None:
            return self._fallback_classify(image)
        
        try:
            # Load image if path is provided
            if isinstance(image, str):
                image = Image.open(image)
            
            # Convert to RGB
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Preprocess image
            inputs = self.processor(images=image, return_tensors="pt")
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Get prediction
            with torch.no_grad():
                outputs = self.model(**inputs)
                logits = outputs.logits
            
            # Get probabilities
            probs = torch.nn.functional.softmax(logits, dim=-1)
            top_prob, top_idx = torch.max(probs, dim=-1)
            
            # Map to room type
            room_idx = top_idx.item()
            confidence = top_prob.item()
            
            if room_idx < len(self.ROOM_LABELS):
                room_type = self.ROOM_LABELS[room_idx]
            else:
                room_type = self._map_to_primary_room(room_idx)
            
            return room_type, confidence
            
        except Exception as e:
            print(f"Classification error: {e}")
            return self._fallback_classify(image)
    
    def classify_room_top_k(self, image: Union[str, Image.Image], k: int = 3) -> List[Tuple[str, float]]:
        """
        Get top-k room type predictions
        
        Args:
            image: PIL Image or path to image
            k: Number of top predictions to return
            
        Returns:
            List of (room_type, confidence) tuples
        """
        if not self.is_loaded or self.processor is None:
            return self._fallback_classify_top_k(image, k)
        
        try:
            if isinstance(image, str):
                image = Image.open(image)
            
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            inputs = self.processor(images=image, return_tensors="pt")
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            with torch.no_grad():
                outputs = self.model(**inputs)
                logits = outputs.logits
            
            probs = torch.nn.functional.softmax(logits, dim=-1)
            top_probs, top_indices = torch.topk(probs, k, dim=-1)
            
            results = []
            for prob, idx in zip(top_probs[0], top_indices[0]):
                room_idx = idx.item()
                confidence = prob.item()
                
                if room_idx < len(self.ROOM_LABELS):
                    room_type = self.ROOM_LABELS[room_idx]
                else:
                    room_type = self._map_to_primary_room(room_idx)
                
                results.append((room_type, confidence))
            
            return results
            
        except Exception as e:
            print(f"Top-k classification error: {e}")
            return self._fallback_classify_top_k(image, k)
    
    def _map_to_primary_room(self, idx: int) -> str:
        """Map model output index to primary room type"""
        mapping = {
            0: 'bedroom',
            1: 'living_room',
            2: 'kitchen',
            3: 'bathroom',
            4: 'office',
            5: 'dining_room',
            6: 'garage',
            7: 'garden',
            8: 'balcony',
            9: 'hallway'
        }
        return mapping.get(idx, 'living_room')
    
    def _fallback_classify(self, image: Union[str, Image.Image]) -> Tuple[str, float]:
        """Fallback rule-based classification"""
        if isinstance(image, str):
            image = Image.open(image)
        
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Simple color-based classification
        small = image.resize((50, 50))
        pixels = list(small.getdata())
        
        avg_r = sum(p[0] for p in pixels) / len(pixels)
        avg_g = sum(p[1] for p in pixels) / len(pixels)
        avg_b = sum(p[2] for p in pixels) / len(pixels)
        
        brightness = (avg_r + avg_g + avg_b) / 3
        warmth = (avg_r - avg_b) / 255
        
        # Simple heuristic classification
        if brightness > 160 and warmth > 0.05:
            return 'kitchen', 0.75
        elif avg_b > avg_r and brightness > 140:
            return 'bathroom', 0.70
        elif brightness < 120 and warmth > 0:
            return 'bedroom', 0.70
        elif brightness > 130 and warmth > -0.1:
            return 'living_room', 0.75
        else:
            return 'office', 0.65
    
    def _fallback_classify_top_k(self, image: Union[str, Image.Image], k: int) -> List[Tuple[str, float]]:
        """Fallback top-k classification"""
        primary_room, conf = self._fallback_classify(image)
        
        results = [(primary_room, conf)]
        remaining = [r for r in self.PRIMARY_ROOMS if r != primary_room]
        
        for i, room in enumerate(remaining[:k-1]):
            remaining_conf = conf * (0.8 - i * 0.15)
            results.append((room, remaining_conf))
        
        return results


class StyleClassifier:
    """
    Classify interior design style from room images
    """
    
    STYLE_LABELS = [
        'modern', 'traditional', 'contemporary',
        'minimalist', 'industrial', 'scandinavian',
        'bohemian', 'farmhouse', 'art_deco', 'mid_century'
    ]
    
    def __init__(self):
        """Initialize style classifier"""
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = None
        self.processor = None
        self.is_loaded = False
        
        # For now, use rule-based classification
        # A full implementation would load a trained model
        self._init_rule_based()
    
    def _init_rule_based(self):
        """Initialize rule-based style classification"""
        print("Using rule-based style classification")
        self.is_loaded = True
    
    def classify_style(self, image: Union[str, Image.Image]) -> Tuple[str, float]:
        """
        Classify the interior design style
        
        Args:
            image: PIL Image or path
            
        Returns:
            Tuple of (style, confidence)
        """
        # Rule-based style classification
        if isinstance(image, str):
            image = Image.open(image)
        
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        small = image.resize((50, 50))
        pixels = list(small.getdata())
        
        avg_r = sum(p[0] for p in pixels) / len(pixels)
        avg_g = sum(p[1] for p in pixels) / len(pixels)
        avg_b = sum(p[2] for p in pixels) / len(pixels)
        
        brightness = (avg_r + avg_g + avg_b) / 3
        variance = np.var([p[0] for p in pixels] + [p[1] for p in pixels] + [p[2] for p in pixels])
        
        # Heuristic style classification
        if variance < 500 and brightness > 140:
            return 'minimalist', 0.75
        elif brightness > 150 and variance < 800:
            return 'modern', 0.70
        elif variance > 1500:
            return 'bohemian', 0.65
        elif brightness < 120:
            return 'traditional', 0.65
        else:
            return 'contemporary', 0.70


def get_ai_pipeline():
    """
    Get the complete AI pipeline for room analysis
    
    Returns:
        Tuple of (RoomClassifier, StyleClassifier)
    """
    room_classifier = RoomClassifier()
    style_classifier = StyleClassifier()
    
    return room_classifier, style_classifier

