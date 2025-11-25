# ai_face_detector.py
import torch
from transformers import CLIPProcessor, CLIPModel
from PIL import Image
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_NAME = "openai/clip-vit-base-patch32"

class AIFaceDetector:
    def __init__(self):
        self.model_name = MODEL_NAME
        self.load_model()
        
    def load_model(self):
        logger.info(f"Loading CLIP model for AI face detection: {self.model_name}")
        self.processor = CLIPProcessor.from_pretrained(self.model_name)
        self.model = CLIPModel.from_pretrained(self.model_name)
        logger.info("✓ AI Face Detector loaded successfully!")
    
    def detect_ai_face(self, image_path):
        """
        Detect if a face is AI-generated or real
        
        Args:
            image_path: Path to face image
            
        Returns:
            dict: AI confidence percentage and detailed results
        """
        try:
            image = Image.open(image_path).convert("RGB")
            
            # Prompts specifically designed for AI face detection
            prompts = [
                # AI-generated face indicators
                "an AI-generated human face",
                "a computer-generated person",
                "a synthetic human face",
                "a deepfake face",
                "a GAN-generated portrait",
                "a digitally created human",
                "an artificial intelligence created face",
                
                # Real face indicators
                "a real human face",
                "a natural photograph of a person",
                "an actual human being",
                "a real person photo",
                "a genuine human face",
                "a natural human portrait",
                
                # Neutral/fallback
                "a human face",
                "a person's face",
                "a portrait of a human"
            ]
            
            inputs = self.processor(
                text=prompts, 
                images=image, 
                return_tensors="pt", 
                padding=True
            )
            
            with torch.no_grad():
                outputs = self.model(**inputs)
            
            # Calculate probabilities
            logits_per_image = outputs.logits_per_image
            probs = logits_per_image.softmax(dim=1).cpu().numpy()[0]
            
            # Group results
            ai_prompts = prompts[:7]    # First 7 are AI-related
            real_prompts = prompts[7:13] # Next 6 are real-related
            neutral_prompts = prompts[13:] # Last 3 are neutral
            
            ai_confidence = sum(probs[i] for i in range(7)) * 100
            real_confidence = sum(probs[i] for i in range(7, 13)) * 100
            neutral_confidence = sum(probs[i] for i in range(13, 16)) * 100
            
            # Get top individual predictions
            results = {}
            for prompt, prob in zip(prompts, probs):
                results[prompt] = round(float(prob) * 100, 2)
            
            # Determine if AI or real
            is_ai = ai_confidence > real_confidence
            main_confidence = ai_confidence if is_ai else real_confidence
            
            return {
                "is_ai_generated": is_ai,
                "ai_confidence": round(ai_confidence, 2),
                "real_confidence": round(real_confidence, 2),
                "neutral_confidence": round(neutral_confidence, 2),
                "main_confidence": round(main_confidence, 2),
                "top_predictions": dict(sorted(results.items(), key=lambda x: x[1], reverse=True)[:5]),
                "all_predictions": results
            }
            
        except Exception as e:
            logger.error(f"AI face detection error: {e}")
            return {"error": str(e)}
    
    def detect_ai_simple(self, image_path):
        """Simple version returning only AI confidence percentage"""
        try:
            result = self.detect_ai_face(image_path)
            if "error" in result:
                return 0.0
            return result["ai_confidence"]
        except:
            return 0.0

# Global detector
ai_face_detector = AIFaceDetector()

def detect_ai_face(image_path):
    """Comprehensive AI face detection"""
    return ai_face_detector.detect_ai_face(image_path)

def detect_ai_face_simple(image_path):
    """Simple AI confidence percentage"""
    return ai_face_detector.detect_ai_simple(image_path)