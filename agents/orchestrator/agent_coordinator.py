import google.generativeai as genai
from typing import Dict, List, Optional
import logging
from agents.specialized_agents.outreach_agent import OutreachAgent
from agents.specialized_agents.forecasting_agent import ForecastingAgent
from agents.specialized_agents.anomaly_agent import AnomalyAgent
from agents.specialized_agents.advisory_agent import AdvisoryAgent
from agents.specialized_agents.image_analysis_agent import ImageAnalysisAgent
# Import the new Voice Tool
from agents.tools.voice_processor import VoiceProcessor
import os
from dotenv import load_dotenv

# Robust .env loading from project root
base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
load_dotenv(os.path.join(base_dir, ".env"))

# Logging Configuration
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("AgentCoordinator")

class AgentCoordinator:
    """
    Orchestrates the intelligent workflow between LLM-powered specialized agents.
    Now supports Bharat-VISTAAR Voice-to-Text for regional languages.
    """
    def __init__(self,
                 ml_api_url: str = "http://localhost:8000",
                 backend_api_url: str = "http://localhost:8080/api",
                 twilio_sid: str = None,
                 twilio_auth_token: str = None,
                 api_base_url: str = "http://localhost:8001"):

        logger.info("Initializing Intelligent Agent Coordinator with Voice Support...")
        self.outreach_agent = OutreachAgent(ml_api_url, backend_api_url)
        self.forecasting_agent = ForecastingAgent(ml_api_url, backend_api_url)
        self.anomaly_agent = AnomalyAgent(ml_api_url, backend_api_url)
        self.advisory_agent = AdvisoryAgent(ml_api_url, backend_api_url)
        self.image_agent = ImageAnalysisAgent()

        # Initialize Voice Processor
        self.voice_processor = VoiceProcessor()
        # Store Twilio Auth for audio downloads
        self.twilio_auth = (twilio_sid, twilio_auth_token) if twilio_sid else None
        self.api_base_url = api_base_url

    def handle_inbound_message(
            self,
            farmer_id: int,
            farmer_name: str,
            phone_number: str,
            message_text: str,
            language: str = "auto",
            soil_type: str = "Loamy Soil",
            season: str = "KHARIF",
            year: int = 2026,
            is_audio: bool = False,
            is_image: bool = False,
            image_url: Optional[str] = None
    ) -> Dict:
        logger.info(f"Coordinator processing incoming message from {farmer_name} | Audio: {is_audio} | Image: {is_image}")

        # STEP 0: Multi-Modal Pest Vision Intercept (IMAGE PIPELINE)
        if is_image and image_url:
            logger.info("Initializing Pest-Vision Image Diagnostic via Gemini...")
            advisory = self.image_agent.generate_advisory(farmer_name, language, image_url, self.twilio_auth)
            
            # Send the Advisory immediately
            from agents.tools.whatsapp_tool import WhatsAppTool
            whatsapp = WhatsAppTool()
            whatsapp.send_message(phone_number, advisory)
            
            return {
                "status": "COMPLETED_PEST_VISION",
                "details": "Image diagnosed and pesticide advisory sent.",
                "advisory": advisory
            }

        # STEP 0.5: Voice-to-Text Transcription (Bharat-VISTAAR Bridge)
        if is_audio:
            if not self.twilio_auth:
                logger.error("Twilio credentials missing in Coordinator. Cannot process audio.")
                return {"status": "ERROR", "details": "Voice Auth Missing"}

            logger.info(f"Downloading and transcribing audio from: {message_text}")
            transcribed_text = self.voice_processor.download_and_transcribe(message_text, self.twilio_auth)

            if not transcribed_text:
                logger.error("Transcription failed or returned empty text.")
                # --- FALLBACK: Notify the farmer their voice note wasn't understood ---
                try:
                    from agents.tools.whatsapp_tool import WhatsAppTool
                    fallback_messages = {
                        "telugu": "క్షమించండి, మీ వాయిస్ నోట్ అర్థం కాలేదు. దయచేసి మీ పంట మరియు ఎకరాల సంఖ్య వచనంలో పంపించండి.\nఉదాహరణ: '5 ఎకరాల్లో పత్తి'",
                        "hindi": "माफ करें, आपका वॉइस नोट समझ नहीं आया। कृपया अपनी फसल और एकड़ की जानकारी टेक्स्ट में भेजें।\nउदाहरण: '5 एकड़ में कपास'",
                        "tamil": "மன்னிக்கவும், உங்கள் குரல் குறிப்பு புரியவில்லை. தயவுசெய்து உங்கள் பயிர் மற்றும் ஏக்கர் தகவலை உரையாக அனுப்பவும்.\nஎடுத்துக்காட்டு: '5 ஏக்கரில் பருத்தி'",
                    }
                    fallback_text = fallback_messages.get(
                        language.lower(),
                        "Sorry, I could not understand your voice note. Please send your crop and acreage details as a text message.\nExample: '5 acres of cotton'"
                    )
                    WhatsAppTool().send_message(phone_number, fallback_text)
                    logger.info("Sent voice-fallback message to farmer.")
                except Exception as fb_err:
                    logger.error(f"Could not send fallback message: {fb_err}")
                return {"status": "ERROR", "details": "Transcription Failed"}

            # Replace the MediaURL with the actual transcribed Telugu/Tamil text
            message_text = transcribed_text
            logger.info(f"Transcription Complete: '{message_text}'")

        # STEP 1: Process via Forecasting Agent (Generates the formatted 'localized_advice' invoice)
        forecast_result = self.forecasting_agent.process_farmer_response(
            farmer_id=farmer_id,
            response_text=message_text,
            language=language,
            soil_type=soil_type,
            season=season,
            year=year
        )

        # Helper to send WhatsApp safely
        def send_whatsapp(to, body, media_url=None):
            if hasattr(self.outreach_agent, 'whatsapp') and self.outreach_agent.whatsapp:
                return self.outreach_agent.whatsapp.send_message(to, body, media_url=media_url)
            else:
                logger.warning(f"WhatsApp tool not available. Content: {body}")
                return {"success": False, "error": "WhatsApp tool not initialized"}

        # Helper to generate and send TTS
        def send_tts_wrapper(to, text, lang):
            sent_audio = False
            if is_audio:
                try:
                    logger.info("Farmer contacted via Audio. Generating outbound TTS audio summary...")
                    # Generate a concise voice summary so we don't bombard them with the whole invoice over audio
                    concise_text = text.split('\n')[0] + ". " + text.split('\n')[1] if '\n' in text else text
                    audio_url = self.voice_processor.text_to_speech(concise_text, language_code=lang, base_url=self.api_base_url)
                    
                    # Logic: Only send media URL if it is a public URL (not localhost)
                    if audio_url and "localhost" not in audio_url and "127.0.0.1" not in audio_url:
                        result = send_whatsapp(to, text, media_url=audio_url)
                        if result.get("success"):
                            sent_audio = True
                            logger.info("Outbound TTS audio sent successfully.")
                        else:
                            logger.warning(f"Failed to send audio media: {result.get('error')}. Falling back to text.")
                    else:
                        logger.warning(f"Audio URL '{audio_url}' is not publicly accessible. Skipping media and sending text only.")
                except Exception as e:
                    logger.error(f"TTS wrapper failed: {e}")
            
            # Fallback to standard text message if audio wasn't sent or if it wasn't an audio request
            if not sent_audio:
                send_whatsapp(to, text)

        # STEP 2: Intelligent Routing Logic
        # Case A: Handle Confusion or Clarification Requests
        if forecast_result.get('sentiment') == "CONFUSED" or forecast_result.get('recommendation') == "PROVIDE_CLARIFICATION":
            logger.info("Routing to Advisory Agent for clarification...")
            context = {"soil_type": soil_type, "current_season": season}
            advice = self.advisory_agent.provide_intelligent_advice(
                farmer_name, message_text, context, language
            )
            send_tts_wrapper(phone_number, advice, language)
            return {"status": "ADVICE_PROVIDED", "details": "Answered general query."}

        # Case B: Handle Failures/Unknown Intent
        if not forecast_result.get('success'):
            logger.warning("Intent parsing failed. Asking for clarification...")
            self.outreach_agent.handle_general_query(
                message_text, farmer_name, language, phone_number,
                soil_type=soil_type, season=season, crop=forecast_result.get('crop_type', 'Crop')
            )
            return {"status": "CLARIFICATION_SENT"}

        # STEP 3: Transactional Flow & Anomaly Detection
        demand_payload = {
            'farmerId': farmer_id,
            'cropType': forecast_result['crop_type'],
            'plannedAreaAcres': forecast_result['area_acres']
        }
        anomaly_result = self.anomaly_agent.check_demand_anomalies(demand_payload)

        # STEP 4: Final Response Dispatch
        if anomaly_result.get('requires_review'):
            logger.info("Anomaly detected. Sending review notification.")
            self.outreach_agent.handle_general_query(
                "Your plan is recorded but requires a brief review due to high input volume.",
                farmer_name, language, phone_number
            )
            final_status = "PENDING_ANOMALY_REVIEW"
        else:
            # SUCCESS PATH: Send the professional invoice!
            if forecast_result.get('localized_advice'):
                logger.info("Sending professional formatted invoice to farmer.")
                send_tts_wrapper(phone_number, forecast_result['localized_advice'], language)
            else:
                logger.info("Localized invoice missing, falling back to standard receipt.")
                self.outreach_agent.send_confirmation_receipt(
                    farmer_name, phone_number, language, forecast_result
                )
            final_status = "COMPLETED_TRANSACTION"

        return {
            "status": final_status,
            "crop": forecast_result.get('crop_type'),
            "area": forecast_result.get('area_acres'),
            "transcription": message_text if is_audio else None
        }