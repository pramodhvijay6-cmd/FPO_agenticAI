"""
FastAPI Application - ML Service Gateway (The Chief of Staff)
Exposes the Multi-Agent System as REST APIs for Spring Boot integration.
Now upgraded with Bharat-VISTAAR Voice Support.
"""
import sys
import os
import traceback
from contextlib import asynccontextmanager

# 1. PATH CONFIGURATION
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(current_dir)
sys.path.append(parent_dir)

from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Load environment variables for Twilio Auth from root .env
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(parent_dir, ".env"))

# 2. LOCAL MODULE IMPORTS
from middleware.rate_limiter import RateLimitMiddleware
from api_gateway.middleware.auth import get_api_key, AuthMiddleware

# 3. CROSS-FOLDER IMPORTS
from agents.orchestrator.agent_coordinator import AgentCoordinator
from routes import prediction_routes, agent_routes, analytics_routes

# Initialize the MAS Coordinator with Twilio Credentials for Voice Processing
# These should be in your .env file
TWILIO_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH = os.getenv("TWILIO_AUTH_TOKEN")
API_BASE_URL = os.getenv("NGROK_URL", "http://localhost:8001")

coordinator = AgentCoordinator(
    twilio_sid=TWILIO_SID,
    twilio_auth_token=TWILIO_AUTH,
    api_base_url=API_BASE_URL
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle events for Agent Warmup and Shutdown"""
    print("=" * 80)
    print("FPO Intelligent Agent System Starting (2026 Release)...")
    print("=" * 80)
    print("Multi-Agent System (MAS) Ready!")
    print("Supporting 15 Indian Languages & Voice (Bharat-VISTAAR)")
    yield
    print("Shutting down Agent Layer...")

# Initialize FastAPI app
app = FastAPI(
    title="FPO Demand Forecasting ML API",
    description="Intelligent Agent gateway with Bharat-VISTAAR Voice Support",
    version="2.1.0",
    lifespan=lifespan
)

# 4. SECURITY & TRAFFIC MIDDLEWARE
app.add_middleware(AuthMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080", "http://localhost:3000", "http://localhost:5173", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RateLimitMiddleware)

# 5. STATIC FILES (For Outbound Voice Audio)
static_dir = os.path.join(current_dir, "static")
os.makedirs(static_dir, exist_ok=True)
os.makedirs(os.path.join(static_dir, "audio"), exist_ok=True)
app.mount("/static", StaticFiles(directory=static_dir), name="static")

# 6. ROUTE REGISTRATION
app.include_router(prediction_routes.router, prefix="/api/ml", tags=["ML Predictions"])
app.include_router(agent_routes.router, prefix="/api/agents", tags=["Agent Services"])
app.include_router(analytics_routes.router, prefix="/api/analytics", tags=["Analytics"])

# 6. DATA SCHEMAS (Updated for Voice)
class InboundMessageRequest(BaseModel):
    farmer_id: int
    farmer_name: str
    phone_number: str
    message_text: str  # Contains either text or the Media URL
    language: str = "telugu"
    soil_type: str = "Loamy Soil"
    season: str = "KHARIF"
    year: int = Field(default=2026)
    is_audio: bool = False  # NEW: Trigger for Voice-to-Text pipeline
    is_image: bool = False  # NEW: Trigger for Image Analysis pipeline
    image_url: str = None   # NEW: URL of the uploaded image

# 7. PRIMARY INTELLIGENCE ENDPOINT
@app.post("/api/agents/coordinator/inbound", tags=["Agent Coordinator"])
async def trigger_coordinator_inbound(
        request: InboundMessageRequest,
        api_key_info: dict = Depends(get_api_key)):
    """
    Primary Entry Point: Receives Text or Voice Media from Java.
    """
    try:
        client_name = api_key_info.get("name", "Unknown Service")
        msg_type = "VOICE" if request.is_audio else "TEXT"
        print(f"[{msg_type} Request] from {client_name} for Farmer: {request.farmer_name}")

        # Execute Multi-Agent Workflow
        result = coordinator.handle_inbound_message(
            farmer_id=request.farmer_id,
            farmer_name=request.farmer_name,
            phone_number=request.phone_number,
            message_text=request.message_text,
            language=request.language,
            soil_type=request.soil_type,
            season=request.season,
            year=request.year,
            is_audio=request.is_audio,
            is_image=request.is_image,
            image_url=request.image_url
        )

        return {
            "success": True,
            "status": result.get("status", "COMPLETED"),
            "transcription": result.get("transcription"), # Returns text if voice was used
            "coordinator_result": result
        }

    except Exception as e:
        print(f"Coordinator Error: {str(e)}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Agent reasoning failed: {str(e)}")

# 8. SYSTEM HEALTH
@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "Agent-Layer", "active_agents": 7}

@app.get("/")
async def root():
    return {"message": "FPO Agent Gateway v2.1 (Voice Enabled)", "docs": "/docs", "year": 2026}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=False)