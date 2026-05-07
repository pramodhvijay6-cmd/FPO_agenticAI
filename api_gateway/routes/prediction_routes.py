"""
ML Inference Endpoints
Handles the extraction of farmer intent and calculation of agricultural prescriptions.
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Optional, List, Dict
import sys
import os

# Add ml_pipeline to path
sys.path.append(os.path.join(os.path.dirname(__file__), '../..'))
from ml_pipeline.nlp.intent_parser import IntentParser
from ml_pipeline.calculator.demand_calculator import DemandCalculator
from ml_pipeline.utils import MLUtils
from api_gateway.middleware.auth import get_api_key

router = APIRouter()

# Initialize ML components
intent_parser = IntentParser()
demand_calculator = DemandCalculator()
ml_utils = MLUtils()

# ============================================================================
# Request/Response Models (Optimized for Java Data Transfer)
# ============================================================================

class IntentParseRequest(BaseModel):
    text: str = Field(..., description="Farmer's response (e.g., '2 acres of cotton')")
    language: str = Field(default="hindi")

class DemandCalculationRequest(BaseModel):
    crop_type: str
    area_acres: float = Field(..., gt=0)
    soil_type: str = "Loamy Soil"

# ============================================================================
# Core Endpoints
# ============================================================================



@router.post("/parse-intent")
async def parse_intent(request: IntentParseRequest, api_key_info: dict = Depends(get_api_key)):
    """
    Extracts structured intent from natural language.
    Processes 15+ Indian dialects using Gemini 1.5 Flash.
    """
    try:
        # Calls the updated NLP logic we synchronized with the Java FarmerInteraction
        result = intent_parser.parse(request.text, request.language)

        return {
            "cropType": result.crop_type,
            "areaAcres": result.area_acres,
            "confidenceScore": result.confidence_score,
            "detectedIntent": result.detected_intent,
            "explanation": result.explanation, # The 'Why' for the Java Admin
            "languageUsed": result.language
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"NLP Parsing Error: {str(e)}")

@router.post("/calculate-demand")
async def calculate_demand(request: DemandCalculationRequest, api_key_info: dict = Depends(get_api_key)):
    """
    Converts land area and crop type into a precise fertilizer and seed list.
    Used by the ForecastingAgent to populate CropDemand entities in Java.
    """
    try:
        # Cross-reference with FPO-approved crop list
        supported_crops = demand_calculator.get_supported_crops()
        if request.crop_type.title() not in supported_crops:
            # Fallback: if exact match fails, use the NLP alias mapping
            request.crop_type = ml_utils.map_alias_to_crop(request.crop_type)

        result = demand_calculator.calculate(
            request.crop_type,
            request.area_acres,
            request.soil_type
        )

        return {
            "seedQuantityKg": result.seed_quantity_kg,
            "fertilizerUreaKg": result.fertilizer_urea_kg,
            "fertilizerDapKg": result.fertilizer_dap_kg,
            "fertilizerPotashKg": result.fertilizer_potash_kg,
            "pesticideRequirementLiters": result.pesticide_requirement_liters,
            "estimatedCostInr": result.estimated_cost_inr
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Calculation Error: {str(e)}")

@router.post("/recommend-crops")
async def recommend_crops(latitude: float, longitude: float, soil: str, season: str):
    """
    Geospatial crop suitability engine.
    Used by the Advisory Agent to suggest alternatives during conversations.
    """
    try:
        recommendations = demand_calculator.get_crop_recommendations(soil, season)
        return {"recommended_crops": recommendations}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Recommendation failed: {str(e)}")

@router.get("/supported-crops")
async def get_crops():
    return {"crops": demand_calculator.get_supported_crops()}