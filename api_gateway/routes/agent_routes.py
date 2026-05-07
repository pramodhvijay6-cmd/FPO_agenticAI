"""
Agent Communication & Workflow Routes
Handles language detection, sentiment trends, and agent-action recommendations.
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Optional, List, Dict
import sys
import os

# Add ml_pipeline to path
sys.path.append(os.path.join(os.path.dirname(__file__), '../..'))

from ml_pipeline.utils import MLUtils
from ml_pipeline.nlp.intent_parser import IntentParser
from agents.specialized_agents.outreach_agent import OutreachAgent # NEW IMPORT
from api_gateway.middleware.auth import get_api_key

router = APIRouter()

# Initialize components
ml_utils = MLUtils()
intent_parser = IntentParser()
outreach_agent = OutreachAgent() # INITIALIZE THE OUTREACH AGENT

# ============================================================================
# Request Models
# ============================================================================
class ConversationValidationRequest(BaseModel):
    farmer_response: str
    expected_intent: str = "crop_planning"
    language: Optional[str] = None

class ConversationContextRequest(BaseModel):
    farmer_id: str
    conversation_id: str
    message_history: List[Dict[str, str]]
    current_message: str
    language: str = "hindi"

# NEW: Model to catch the payload from Java Spring Boot
class OutreachTriggerRequest(BaseModel):
    farmer_name: str
    phone_number: str
    language: str
    fpo_name: str = "Local FPO"
    season: str = "Kharif 2026"

# ============================================================================
# Intelligence Endpoints
# ============================================================================

# NEW: The missing bridge endpoint! Java calls this to trigger the AI message.
@router.post("/outreach/send-survey")
async def trigger_outreach_survey(
        request: OutreachTriggerRequest,
        api_key_info: dict = Depends(get_api_key)):
    """
    Receives trigger from Java Backend.
    Commands the OutreachAgent to draft and send a localized WhatsApp message.
    """
    try:
        result = outreach_agent.send_survey_trigger(
            farmer_name=request.farmer_name,
            phone_number=request.phone_number,
            language=request.language,
            fpo_name=request.fpo_name,
            season=request.season
        )
        return {"success": True, "details": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/validate-response")
async def validate_conversation_response(
        request: ConversationValidationRequest,
        api_key_info: dict = Depends(get_api_key)):
    """
    Validates if the farmer's response matches the expected flow.
    """
    try:
        language = request.language or ml_utils.detect_language(request.farmer_response)
        parsed = intent_parser.parse(request.farmer_response, language)
        sentiment = ml_utils.analyze_sentiment(request.farmer_response, language)

        is_valid = parsed.confidence_score >= 0.6 and parsed.crop_type != "Unknown"
        needs_clarification = (parsed.confidence_score < 0.7 or
                               sentiment.sentiment in ["CONFUSED", "FRUSTRATED"])

        return {
            "is_valid": is_valid,
            "needs_clarification": needs_clarification,
            "confidence": parsed.confidence_score,
            "sentiment": sentiment.sentiment,
            "detected_intent": parsed.detected_intent,
            "recommendation": _get_agent_recommendation(is_valid, needs_clarification, sentiment.sentiment),
            "language_used": language
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/analyze-conversation")
async def analyze_conversation_context(
        request: ConversationContextRequest,
        api_key_info: dict = Depends(get_api_key)):
    """
    Analyzes the 'Mood' of the entire conversation.
    """
    try:
        sentiments = []
        for msg in request.message_history:
            if msg.get('role') == 'user' or msg.get('sender') == 'farmer':
                sent = ml_utils.analyze_sentiment(msg['text'], request.language)
                sentiments.append(sent.sentiment)

        frustration_count = sentiments.count("FRUSTRATED")
        health = "GOOD"
        if frustration_count >= 2:
            health = "POOR"
        elif "CONFUSED" in sentiments:
            health = "NEEDS_IMPROVEMENT"

        return {
            "conversation_id": request.conversation_id,
            "health": health,
            "sentiment_trend": sentiments,
            "action": "ESCALATE_TO_HUMAN" if health == "POOR" else "CONTINUE_AI"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# Helper Logic
# ============================================================================
def _get_agent_recommendation(is_valid: bool, needs_clarification: bool, sentiment: str) -> str:
    if sentiment == "FRUSTRATED": return "HANDOFF_TO_HUMAN"
    if sentiment == "CONFUSED": return "SIMPLIFY_LANGUAGE"
    if needs_clarification: return "ASK_FOR_CROP_AND_AREA"
    if is_valid: return "CALCULATE_INPUTS"
    return "REPHRASE_WELCOME"

@router.get("/agent-config")
async def get_agent_configuration():
    """Returns the capabilities of the current Agentic System."""
    return {
        "active_agents": ["Outreach", "Forecasting", "Anomaly", "Advisory", "Procurement"],
        "supported_languages": [
            "hindi", "marathi", "gujarati", "tamil", "telugu", "kannada",
            "malayalam", "bengali", "punjabi", "odia", "assamese", "bhojpuri",
            "haryanvi", "chhattisgarhi", "english"
        ],
        "version": "2.1.0-2026-RELEASE"
    }