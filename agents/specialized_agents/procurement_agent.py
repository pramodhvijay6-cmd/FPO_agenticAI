import os
import logging
import google.generativeai as genai
from typing import Dict, List, Optional
from datetime import datetime
from dotenv import load_dotenv

# Load API Key
base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
load_dotenv(os.path.join(base_dir, ".env"))
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
logger = logging.getLogger("ProcurementAgent")

class ProcurementAgent:
    """
    Intelligent Procurement Agent.
    Optimizes bulk purchasing and analyzes supplier quotes using LLM reasoning.
    """

    # FIX: Updated to accept both URLs from the Coordinator
    def __init__(self, ml_api_url: str = None, backend_api_url: str = None):
        self.ml_api_url = ml_api_url or os.getenv("ML_SERVICE_URL", "http://localhost:8000")
        self.backend_api_url = backend_api_url or os.getenv("BACKEND_API_URL", "http://localhost:8080/api")
        self.agent_id = "procurement-agent"
        model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
        self.model = genai.GenerativeModel(model_name)

    def get_strategic_procurement_plan(self, items: List[Dict], suppliers: List[Dict], language: str = "english") -> str:
        prompt = f"""
        You are a Strategic Procurement Officer for an FPO. 
        Analyze the following data and provide a procurement recommendation in {language}.
        
        Items Needed: {items}
        Available Supplier Quotes: {suppliers}
        
        Tasks:
        1. Identify the most cost-effective supplier.
        2. Highlight any risks (e.g., long delivery times or low ratings).
        3. Suggest a negotiation tactic to get an additional bulk discount.
        4. Summarize the total potential savings for the FPO.
        
        Format the response professionally with bullet points.
        """
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            logger.error(f"Procurement LLM Error: {e}")
            return "Error generating strategic procurement plan."

    def calculate_savings_report(self, season: str, year: int, total_cost: float, market_avg: float) -> Dict:
        savings = market_avg - total_cost
        percentage = (savings / market_avg) * 100 if market_avg > 0 else 0
        return {
            'success': True,
            'season': season,
            'year': year,
            'actual_cost': total_cost,
            'savings_achieved': savings,
            'savings_percentage': round(percentage, 2),
            'impact_statement': f"By aggregating demand, the FPO saved ₹{savings:,.2f} for its members."
        }