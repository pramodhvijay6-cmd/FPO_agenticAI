import os
import logging
import google.generativeai as genai
from typing import Dict, List, Optional
from dotenv import load_dotenv

# Load API Key
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

logger = logging.getLogger("AdvisoryAgent")

class AdvisoryAgent:

    def __init__(self, ml_api_url: str = "http://localhost:8000", backend_api_url: str = "http://localhost:8080/api"):
        self.ml_api_url = ml_api_url
        self.backend_api_url = backend_api_url
        self.agent_id = "advisory-agent"
        model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
        self.model = genai.GenerativeModel(model_name)

    def provide_intelligent_advice(self, farmer_name: str, query: str, context: Dict, language: str) -> str:
        """
        Main entry point for conversational advice.
        Uses farmer context (soil, location, history) to personalize the LLM response.
        """
        # context contains: soil_type, previous_crop, current_season, land_size
        prompt = f"""
        You are an expert Agronomist assisting a farmer named {farmer_name}.
        Farmer Context:
        - Soil Type: {context.get('soil_type')}
        - Previous Crop: {context.get('previous_crop')}
        - Current Season: {context.get('current_season')}
        
        Farmer's Question: "{query}"
        
        Instruction:
        1. Provide a scientifically sound and practical answer in {language}.
        2. Tailor the advice specifically to their soil and season.
        3. If they ask about pests, suggest organic and chemical FPO-approved solutions.
        4. Keep the tone encouraging and professional.
        5. Use bullet points for readability.
        """

        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            logger.error(f"LLM Advisory Error: {e}")
            return "I apologize, but I am having trouble connecting to my knowledge base. Please try again later."

    def get_rotation_strategy(self, crop: str, season: str, soil: str, language: str) -> str:
        """Generates a multi-season rotation plan for soil health."""
        prompt = f"""
        Generate a crop rotation recommendation in {language}.
        Previous Crop: {crop}
        Current Season: {season}
        Soil Type: {soil}
        
        Explain WHY this rotation helps with soil nitrogen and pest cycles.
        """
        response = self.model.generate_content(prompt)
        return response.text.strip()

    def check_satellite_ndvi(self, lat: float, lon: float, field_polygon: Optional[str] = None) -> Dict:
        """
        Simulates interacting with Google Earth Engine or Sentinel-2 APIs 
        to fetch Vegetation Indices (NDVI) for a specific field plot.
        Returns mock data indicating low greenness in a specific sector.
        """
        # In a real environment, this would call agro-satellite APIs.
        logger.info(f"Fetching Sentinel-2 NDVI data for Lat: {lat}, Lon: {lon}")
        
        # Simulating a low-nitrogen detection scenario
        return {
            "status": "SUCCESS",
            "average_ndvi": 0.28, # < 0.3 indicates severe stress/low foliage
            "affected_zone": "North-East",
            "stress_type": "Low Nitrogen",
            "recommended_action_kg": 10,
            "recommended_input": "Urea"
        }

    def generate_proactive_ndvi_warning(
        self, farmer_name: str, acres: float, lat: float, lon: float, language: str = "English"
    ) -> Optional[str]:
        """
        Checks satellite data. If NDVI is low, utilizes Gemini to generate a highly 
        specific, proactive spot-application warning to prevent crop failure.
        """
        ndvi_data = self.check_satellite_ndvi(lat, lon)
        
        if ndvi_data.get("average_ndvi", 1.0) < 0.3:
            zone = ndvi_data.get("affected_zone")
            input_type = ndvi_data.get("recommended_input")
            qty = ndvi_data.get("recommended_action_kg")
            
            prompt = f"""
            You are an AI Agricultural Agent. 
            We have detected low nitrogen via Sentinel-2 satellite imagery on a farmer's plot.
            
            Farmer Name: {farmer_name}
            Plot Size: {acres} acres
            Affected Area: {zone} corner
            Recommendation: Spot-application of {qty}kg {input_type}
            
            Write a 2-sentence proactive warning SMS in EXACTLY {language}.
            Crucially, it MUST follow this specific tone and structure format:
            "{farmer_name} Garu, satellite data shows low nitrogen in the {zone} corner of your {acres}-acre plot. We recommend a spot-application of {qty}kg {input_type}."
            
            Do not include any other text, greetings, or pleasantries outside of the requested format.
            """
            
            try:
                response = self.model.generate_content(prompt)
                return response.text.replace('<Response>', '').replace('</Response>', '').strip()
            except Exception as e:
                logger.error(f"NDVI Warning Generation Error: {e}")
                return f"{farmer_name} Garu, satellite data shows low nitrogen in the {zone} corner of your {acres}-acre plot. We recommend a spot-application of {qty}kg {input_type}."
        
        return None