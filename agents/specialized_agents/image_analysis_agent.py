import logging
import os
import json
import base64
import requests
from typing import Dict, Optional
from io import BytesIO

logger = logging.getLogger("ImageAnalysisAgent")

class ImageAnalysisAgent:
    """
    Analyzes crop images via native Gemini 2.5 Flash REST API to detect pests/diseases,
    bypassing old SDK limitations.
    """
    def __init__(self, config_path: Optional[str] = None):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            logger.warning("GEMINI_API_KEY not found in environment.")
        
        self.model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")

        if config_path is None:
            current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            config_path = os.path.join(current_dir, 'ml_pipeline', 'calculator', 'crop_config.json')

        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
            self.disease_treatments = self.config.get('disease_treatments', {})
        except Exception as e:
            logger.error(f"Failed to load crop configuration for ImageAnalysisAgent: {e}")
            self.disease_treatments = {}

    def diagnose_disease_from_url(self, image_url: str, twilio_auth: Optional[tuple] = None) -> str:
        """Downloads the image and passes it to Gemini Vision via REST API."""
        try:
            logger.info(f"Downloading image from {image_url}...")
            # For Twilio Media URLs
            headers = {"User-Agent": "Mozilla/5.0"}
            response = requests.get(image_url, auth=twilio_auth, headers=headers, timeout=15)
            response.raise_for_status()
            
            image_b64 = base64.b64encode(response.content).decode("utf-8")
            logger.info("Image downloaded. Sending to Gemini 2.5 Flash REST API...")
            
            prompt = (
                "You are an expert FPO Agronomist. Look at this crop image and identify the disease or pest. "
                "Provide a structured and perfect insight into the disease. "
                "Include what the disease is, how it affects the plant, and what specific FPO-approved pesticides, fertilizers, or biological controls should be used to reduce the damage to the leaf and crop. "
                "Explain why this treatment works and how it solves the problem."
            )
            
            gemini_url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:generateContent?key={self.api_key}"
            payload = {
                "contents": [{
                    "parts": [
                        {"text": prompt},
                        {
                            "inline_data": {
                                "mime_type": "image/jpeg",
                                "data": image_b64
                            }
                        }
                    ]
                }]
            }
            
            res = requests.post(gemini_url, json=payload, headers={"Content-Type": "application/json"}, timeout=30)
            res.raise_for_status()
            vision_response = res.json()
            
            text_result = vision_response.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")
            if not text_result:
                raise ValueError("Empty response from Gemini Vision API")
                
            logger.info("Vision analysis successful.")
            return text_result.strip()
        except Exception as e:
            logger.error(f"Vision API or Image Download failed for {image_url}. Details: {str(e)}")
            return "Unknown Disease/Pest or unable to process image."

    def generate_advisory(self, farmer_name: str, language: str, image_url: str, twilio_auth: Optional[tuple] = None) -> str:
        """
        Diagnoses the image, looks up the pesticide, and formats a response.
        """
        detailed_diagnosis = self.diagnose_disease_from_url(image_url, twilio_auth)
        
        if "Unknown Disease/Pest or unable to process image" in detailed_diagnosis:
            logger.warning("Image processing failed, skipping translation.")
            return "❌ We were unable to process your crop image. Please ensure the image is clear and try again."

        # Format the advisory
        # Use generative model to translate exactly into the requested language if needed
        advisory_prompt = f"""
        Act as an FPO Agronomist advising farmer {farmer_name} in the {language} language.
        Here is the detailed diagnosis and treatment plan for their crop image:
        
        {detailed_diagnosis}
        
        Translate and format this entire diagnosis and treatment plan nicely for a WhatsApp message.
        Make it professional, empathetic, and culturally appropriate for the {language} language.
        Ensure all the structural insights and chemical/biological recommendations from the diagnosis are preserved in the translation.
        """
        try:
            translation_model = genai.GenerativeModel(self.model_name)
            adv_response = translation_model.generate_content(advisory_prompt)
            return adv_response.text.strip()
        except Exception as e:
            logger.error(f"Failed to generate multilingual advisory: {e}")
            return f"Diagnosis (Translation failed, displaying English): {detailed_diagnosis}"
