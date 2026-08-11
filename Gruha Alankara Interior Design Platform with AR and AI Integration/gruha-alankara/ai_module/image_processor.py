"""
Gruha Alankara - Image Processor Module
Image processing and room type detection using computer vision and AI

Author: College Project
Version: 1.0
"""

from PIL import Image
import os
import numpy as np
from typing import Tuple, Optional, Union, Dict, Any

# Try to import transformers, fall back to rule-based if not available
try:
    from transformers import pipeline, AutoImageProcessor, AutoModelForImageClassification
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    print("Transformers not available. Using rule-based detection.")


class ImageProcessor:
    """
    Image processing class for interior design application
    Handles image loading, resizing, normalization, and format conversion
    """
    
    STANDARD_SIZE = (224, 224)
    THUMBNAIL_SIZE = (400, 400)
    
    # ImageNet normalization values
    NORMALIZE_MEAN = [0.485, 0.456, 0.406]
    NORMALIZE_STD = [0.229, 0.224, 0.225]
    
    def __init__(self, target_size: Optional[Tuple[int, int]] = None):
        """
        Initialize the image processor
        
        Args:
            target_size: Target size for processing (default: 224x224)
        """
        self.target_size = target_size or self.STANDARD_SIZE
    
    def process_image(self, image_path: str, target_size: Optional[Tuple[int, int]] = None) -> Image.Image:
        """
        Process an image for AI model input (resize, normalize, convert)
        
        Args:
            image_path: Path to the image file
            target_size: Optional target size override
            
        Returns:
            PIL Image object
        """
        if target_size is None:
            target_size = self.target_size
            
        image = Image.open(image_path)
        
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Resize image
        image = image.resize(target_size, Image.Resampling.LANCZOS)
        
        return image
    
    def preprocess_for_model(self, image_path: str) -> np.ndarray:
        """
        Preprocess image for deep learning model
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Numpy array normalized for model input
        """
        # Load and resize image
        image = self.process_image(image_path)
        
        # Convert to numpy array
        img_array = np.array(image).astype(np.float32) / 255.0
        
        # Apply ImageNet normalization
        for i in range(3):
            img_array[:, :, i] = (img_array[:, :, i] - self.NORMALIZE_MEAN[i]) / self.NORMALIZE_STD[i]
        
        # Add batch dimension
        img_array = np.expand_dims(img_array, axis=0)
        
        return img_array
    
    def create_thumbnail(self, image_path: str, output_path: str) -> str:
        """
        Create a thumbnail of the image
        
        Args:
            image_path: Path to the source image
            output_path: Path to save the thumbnail
            
        Returns:
            Path to the saved thumbnail
        """
        image = Image.open(image_path)
        
        # Create thumbnail maintaining aspect ratio
        image.thumbnail(self.THUMBNAIL_SIZE, Image.Resampling.LANCZOS)
        
        # Ensure RGB mode
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        image.save(output_path, quality=85)
        return output_path
    
    def validate_image(self, image_path: str) -> bool:
        """
        Validate if the file is a valid image
        
        Args:
            image_path: Path to the image file
            
        Returns:
            True if valid image, False otherwise
        """
        try:
            with Image.open(image_path) as img:
                img.verify()
            return True
        except Exception:
            return False
    
    def get_image_info(self, image_path: str) -> dict:
        """
        Get information about an image
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Dictionary with image information
        """
        try:
            with Image.open(image_path) as img:
                return {
                    'format': img.format,
                    'mode': img.mode,
                    'size': img.size,
                    'width': img.width,
                    'height': img.height,
                    'file_size': os.path.getsize(image_path)
                }
        except Exception as e:
            return {'error': str(e)}
    
    def convert_format(self, image_path: str, output_path: str, format: str = 'JPEG') -> str:
        """
        Convert image to different format
        
        Args:
            image_path: Path to source image
            output_path: Path to save converted image
            format: Target format (JPEG, PNG, etc.)
            
        Returns:
            Path to converted image
        """
        image = Image.open(image_path)
        
        if image.mode in ('RGBA', 'LA') and format == 'JPEG':
            # Create white background for transparency
            background = Image.new('RGB', image.size, (255, 255, 255))
            background.paste(image, mask=image.split()[-1])
            image = background
        elif image.mode != 'RGB':
            image = image.convert('RGB')
        
        image.save(output_path, format=format)
        return output_path


class RoomDetector:
    """
    Room type detection using image analysis
    Uses Transformers pipeline when available, falls back to rule-based detection
    """
    
    def __init__(self):
        self.room_types = [
            'bedroom', 'living_room', 'kitchen', 
            'bathroom', 'office', 'dining_room', 
            'garage', 'garden'
        ]
        
        # Map model labels to room types
        self.label_mapping = {
            'bedroom': 'bedroom',
            'living room': 'living_room',
            'kitchen': 'kitchen',
            'bathroom': 'bathroom',
            'office': 'office',
            'dining room': 'dining_room',
            'garage': 'garage',
            'garden': 'garden',
            'studio': 'living_room',
            'hallway': 'living_room',
            'closet': 'bedroom',
        }
        
        # Initialize Transformers pipeline if available
        self.classifier = None
        if TRANSFORMERS_AVAILABLE:
            try:
                # Use a general image classification model
                self.classifier = pipeline(
                    "image-classification", 
                    model="google/mobilenet_v2_100_224",
                    top_k=10
                )
                print("Transformers pipeline initialized successfully")
            except Exception as e:
                print(f"Could not initialize Transformers: {e}")
                self.classifier = None
    
    def detect_room_type(self, image: Union[str, Image.Image]) -> str:
        """
        Detect room type from image using Transformers or rule-based fallback
        
        Args:
            image: PIL Image object or path to image file
            
        Returns:
            Detected room type string
        """
        # Try Transformers first if available
        if self.classifier is not None:
            try:
                result = self._detect_with_transformers(image)
                if result:
                    return result
            except Exception as e:
                print(f"Transformers detection failed: {e}")
        
        # Fall back to rule-based detection
        return self._detect_rule_based(image)
    
    def _detect_with_transformers(self, image: Union[str, Image.Image]) -> Optional[str]:
        """
        Detect room type using Transformers pipeline
        
        Args:
            image: PIL Image object or path
            
        Returns:
            Detected room type or None
        """
        if isinstance(image, str):
            image = Image.open(image)
        
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Get predictions
        predictions = self.classifier(image)
        
        # Find matching room type in predictions
        for pred in predictions:
            label = pred['label'].lower()
            for key, room_type in self.label_mapping.items():
                if key in label:
                    return room_type
        
        return None
    
    def _detect_rule_based(self, image: Union[str, Image.Image]) -> str:
        """
        Detect room type using rule-based color analysis
        
        Args:
            image: PIL Image object or path to image file
            
        Returns:
            Detected room type string
        """
        # Handle both PIL Image and file path
        if isinstance(image, str):
            image = Image.open(image)
        
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Resize for faster processing
        small_image = image.resize((100, 100))
        pixels = list(small_image.getdata())
        
        # Calculate color statistics
        avg_red = sum(p[0] for p in pixels) / len(pixels)
        avg_green = sum(p[1] for p in pixels) / len(pixels)
        avg_blue = sum(p[2] for p in pixels) / len(pixels)
        
        brightness = (avg_red + avg_green + avg_blue) / 3
        warmth = (avg_red - avg_blue) / 255
        
        # Calculate variance
        variances = []
        for i in range(3):
            channel = [p[i] for p in pixels]
            mean = sum(channel) / len(channel)
            variance = sum((x - mean) ** 2 for x in channel) / len(channel)
            variances.append(variance)
        avg_variance = sum(variances) / 3
        
        # Classification based on color analysis
        if brightness > 150 and warmth > 0.1:
            return 'kitchen'
        elif brightness > 140 and avg_blue > avg_red:
            return 'bathroom'
        elif avg_variance < 1000 and 80 < brightness < 150:
            return 'office'
        elif warmth > 0 and avg_variance < 1500:
            return 'bedroom'
        elif avg_variance > 1200 and brightness > 100:
            return 'living_room'
        elif avg_green > avg_red and avg_green > avg_blue:
            return 'garden'
        elif avg_variance > 1500 and brightness > 120:
            return 'dining_room'
        else:
            return 'living_room'  # Default fallback
    
    def get_confidence(self, image: Union[str, Image.Image]) -> Dict[str, float]:
        """
        Get detection confidence scores for each room type
        
        Args:
            image: PIL Image object or path to image file
            
        Returns:
            Dictionary with room types and confidence scores
        """
        if isinstance(image, str):
            image = Image.open(image)
        
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        small_image = image.resize((100, 100))
        pixels = list(small_image.getdata())
        
        avg_red = sum(p[0] for p in pixels) / len(pixels)
        avg_green = sum(p[1] for p in pixels) / len(pixels)
        avg_blue = sum(p[2] for p in pixels) / len(pixels)
        
        brightness = (avg_red + avg_green + avg_blue) / 3
        warmth = (avg_red - avg_blue) / 255
        
        # Simple confidence scoring
        confidences = {}
        
        # Kitchen confidence
        if brightness > 150 and warmth > 0.1:
            confidences['kitchen'] = min(0.9, (brightness - 150) / 50 + warmth)
        else:
            confidences['kitchen'] = 0.1
        
        # Bathroom confidence
        if brightness > 140 and avg_blue > avg_red:
            confidences['bathroom'] = min(0.9, (brightness - 140) / 60 + (avg_blue - avg_red) / 255)
        else:
            confidences['bathroom'] = 0.1
        
        # Bedroom confidence
        if warmth > 0 and 50 < brightness < 150:
            confidences['bedroom'] = min(0.9, warmth + (150 - brightness) / 100)
        else:
            confidences['bedroom'] = 0.1
        
        # Living room confidence
        if brightness > 100:
            confidences['living_room'] = min(0.9, brightness / 200)
        else:
            confidences['living_room'] = 0.3
        
        # Default other room types
        for room in ['office', 'dining_room', 'garage', 'garden']:
            confidences[room] = 0.1
        
        return confidences

