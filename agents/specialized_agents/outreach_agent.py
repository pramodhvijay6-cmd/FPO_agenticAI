import os
import logging
import google.generativeai as genai
from typing import Dict, Optional
from agents.tools.whatsapp_tool import WhatsAppTool
from agents.tools.sms_tool import SMSTool
from dotenv import load_dotenv

# Load API Key
# Robust .env loading from project root
base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
load_dotenv(os.path.join(base_dir, ".env"))
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

logger = logging.getLogger("OutreachAgent")

class OutreachAgent:
    """
    Intelligent Outreach Agent for proactive farmer communication.
    Uses LLM to draft native-language messages and receipts across 15+ Indian languages.
    """
    def __init__(self, ml_api_url: str = "http://localhost:8000", backend_api_url: str = "http://localhost:8080/api"):
        self.ml_api_url = ml_api_url
        self.backend_api_url = backend_api_url

        # Using Gemini 1.5/2.0 Flash for fast, multilingual generation
        model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
        self.model = genai.GenerativeModel(model_name)

        # Communication Tools
        try:
            self.whatsapp = WhatsAppTool()
            self.whatsapp_available = True
        except Exception as e:
            logger.warning(f"WhatsApp tool unavailable: {e}")
            self.whatsapp_available = False

    # Maps Java enum values to proper language names Gemini understands
    LANGUAGE_MAP = {
        "HINDI": "Hindi", "ENGLISH": "English", "MARATHI": "Marathi",
        "TAMIL": "Tamil", "TELUGU": "Telugu", "PUNJABI": "Punjabi",
        "KANNADA": "Kannada", "GUJARATI": "Gujarati", "BENGALI": "Bengali",
        "MALAYALAM": "Malayalam", "ODIA": "Odia", "ASSAMESE": "Assamese",
        "BHOJPURI": "Bhojpuri", "MAITHILI": "Maithili", "KONKANI": "Konkani",
    }

    def _normalize_language(self, language: str) -> str:
        """Converts Java enum uppercase (TELUGU) to proper title-case (Telugu) for Gemini."""
        if not language:
            return "Hindi"
        upper = language.upper().strip()
        return self.LANGUAGE_MAP.get(upper, language.title())

    def send_survey_trigger(self, farmer_name: str, phone_number: str, language: str, fpo_name: str, season: str):
        """Sends the initial proactive message to the farmer in their native language."""
        language = self._normalize_language(language)

        prompt = f"""
        You are a trusted, empathetic local FPO coordinator for {fpo_name}. Generate a proactive WhatsApp outreach message.
        
        CRITICAL RULES:
        1. TARGET LANGUAGE: Translate the ENTIRE blueprint below into EXACTLY: {language}. Ensure the tone is warm, polite, and deeply respectful to an Indian farmer. Do not use English unless requested.
        2. NO CODE TAGS: Output ONLY plain text with emojis. Do NOT use XML, HTML, or <Response> tags.
        3. TONE: Use the culturally appropriate greeting for {language} (e.g., Namaskar, Vanakkam, Namaskaram).

        FORMAT BLUEPRINT (Translate this entire structure into {language}):
        
        Hello {farmer_name} ji! 🙏
        We at {fpo_name} are collecting demand for the upcoming {season} season. 
        If you tell us your plan now, we will buy high-quality seeds and fertilizers directly from manufacturers to get you a heavy bulk discount! 💰
        
        Please reply with:
        1. Which crop will you plant?
        2. On how many acres?
        
        Example reply: "Cotton on 2 acres"
        
        We are waiting for your reply to secure your discount! 🌾
        """
        try:
            response = self.model.generate_content(prompt)
            message_body = response.text.replace('<Response>', '').replace('</Response>', '').strip()
            if self.whatsapp_available:
                return self.whatsapp.send_message(phone_number, message_body)
            return {"success": True, "message": message_body, "warning": "WhatsApp inactive"}
        except Exception as e:
            logger.error(f"Gemini error for {farmer_name}: {e}. Trying once more...")
            try:
                # Retry once before falling back
                response = self.model.generate_content(prompt)
                message_body = response.text.replace('<Response>', '').replace('</Response>', '').strip()
                if self.whatsapp_available:
                    return self.whatsapp.send_message(phone_number, message_body)
            except Exception as e2:
                logger.error(f"Retry also failed: {e2}. Using native fallback.")

            # Native-language rich fallbacks — structured like a real FPO WhatsApp outreach
            SURVEY_FALLBACKS = {
                "Telugu": (
                    f"🙏 *నమస్కారం {farmer_name} గారూ!*\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"మేము *{fpo_name}* నుండి మాట్లాడుతున్నాము.\n\n"
                    f"🌾 *{season} సీజన్ ప్రత్యేక పథకం* అందుబాటులో ఉంది!\n\n"
                    f"మీరు ఇప్పుడు మీ పంట ప్రణాళికను చెబితే, మేము విత్తనాలు & ఎరువులను "
                    f"నేరుగా తయారీదారు నుండి కొనుగోలు చేసి మీకు *భారీ బల్క్ డిస్కౌంట్* ఇస్తాము! 💰\n\n"
                    f"📝 *దయచేసి ఈ విధంగా సమాధానం ఇవ్వండి:*\n"
                    f"1️⃣ మీరు ఏ పంట వేస్తారు?\n"
                    f"2️⃣ ఎన్ని ఎకరాలలో?\n\n"
                    f"✅ *ఉదాహరణ:* \"3 ఎకరాలలో వరి\"\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"మీ డిస్కౌంట్ ఖరారు చేయడానికి మేము ఎదురుచూస్తున్నాము! 🌾"
                ),
                "Hindi": (
                    f"🙏 *नमस्कार {farmer_name} जी!*\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"हम *{fpo_name}* की ओर से बात कर रहे हैं।\n\n"
                    f"🌾 *{season} सीज़न की विशेष योजना* शुरू हो गई है!\n\n"
                    f"अगर आप अभी अपनी फसल की योजना बताएं, तो हम बीज और खाद सीधे "
                    f"निर्माता से खरीदकर आपको *भारी बल्क डिस्काउंट* दिलाएंगे! 💰\n\n"
                    f"📝 *कृपया इस तरह जवाब दें:*\n"
                    f"1️⃣ कौन सी फसल लगाएंगे?\n"
                    f"2️⃣ कितने एकड़ में?\n\n"
                    f"✅ *उदाहरण:* \"4 एकड़ में धान\"\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"आपके जवाब का इंतज़ार है! 🌾"
                ),
                "Tamil": (
                    f"🙏 *வணக்கம் {farmer_name} ஐயா!*\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"நாங்கள் *{fpo_name}* சார்பாக தொடர்பு கொள்கிறோம்.\n\n"
                    f"🌾 *{season} சீசன் சிறப்பு திட்டம்* தொடங்கியுள்ளது!\n\n"
                    f"உங்கள் பயிர் திட்டத்தை இப்போதே தெரிவித்தால், விதைகள் மற்றும் உரங்களை "
                    f"நேரடியாக உற்பத்தியாளரிடமிருந்து வாங்கி *மொத்த தள்ளுபடி* வழங்குவோம்! 💰\n\n"
                    f"📝 *இவ்வாறு பதில் அனுப்பவும்:*\n"
                    f"1️⃣ என்ன பயிர் சாகுபடி செய்வீர்கள்?\n"
                    f"2️⃣ எத்தனை ஏக்கரில்?\n\n"
                    f"✅ *உதாரணம்:* \"3 ஏக்கர் நெல்\"\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"உங்கள் பதிலுக்காக காத்திருக்கிறோம்! 🌾"
                ),
                "Marathi": (
                    f"🙏 *नमस्कार {farmer_name} जी!*\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"आम्ही *{fpo_name}* कडून बोलत आहोत.\n\n"
                    f"🌾 *{season} हंगामाची विशेष योजना* सुरू झाली आहे!\n\n"
                    f"तुम्ही आत्ता तुमची पीक योजना सांगितली तर आम्ही बियाणे व खते थेट "
                    f"उत्पादकाकडून खरेदी करून *मोठी सवलत* देऊ! 💰\n\n"
                    f"📝 *कृपया असे उत्तर द्या:*\n"
                    f"1️⃣ कोणते पीक घेणार आहात?\n"
                    f"2️⃣ किती एकरावर?\n\n"
                    f"✅ *उदाहरण:* \"5 एकर कापूस\"\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"तुमच्या उत्तराची प्रतीक्षा आहे! 🌾"
                ),
                "Kannada": (
                    f"🙏 *ನಮಸ್ಕಾರ {farmer_name} ಅವರೆ!*\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"ನಾವು *{fpo_name}* ಪರವಾಗಿ ಮಾತನಾಡುತ್ತಿದ್ದೇವೆ.\n\n"
                    f"🌾 *{season} ಋತುವಿನ ವಿಶೇಷ ಯೋಜನೆ* ಪ್ರಾರಂಭವಾಗಿದೆ!\n\n"
                    f"ಇದೀಗ ನಿಮ್ಮ ಬೆಳೆ ಯೋಜನೆ ತಿಳಿಸಿದರೆ, ನೇರವಾಗಿ ತಯಾರಕರಿಂದ "
                    f"ಖರೀದಿಸಿ ನಿಮಗೆ *ದೊಡ್ಡ ರಿಯಾಯಿತಿ* ಕೊಡುತ್ತೇವೆ! 💰\n\n"
                    f"📝 *ದಯವಿಟ್ಟು ಹೀಗೆ ಉತ್ತರಿಸಿ:*\n"
                    f"1️⃣ ಯಾವ ಬೆಳೆ ಬೆಳೆಯಲಿದ್ದೀರಿ?\n"
                    f"2️⃣ ಎಷ್ಟು ಎಕರೆಯಲ್ಲಿ?\n\n"
                    f"✅ *ಉದಾಹರಣೆ:* \"2 ಎಕರೆ ಹತ್ತಿ\"\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"ನಿಮ್ಮ ಉತ್ತರಕ್ಕಾಗಿ ಕಾಯುತ್ತಿದ್ದೇವೆ! 🌾"
                ),
                "Gujarati": (
                    f"🙏 *નમસ્કાર {farmer_name} ભાઈ!*\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"અમે *{fpo_name}* તરફથી વાત કરીએ છીએ.\n\n"
                    f"🌾 *{season} સિઝનની વિશેષ યોજના* શરૂ થઈ ગઈ છે!\n\n"
                    f"જો તમે અત્યારે જ તમારી ખેતીની યોજના જણાવો, તો અમે બિયારણ અને ખાતર "
                    f"સીધા ઉત્પાદક પાસેથી ખરીદીને *ભારે ભાવ ઘટાડો* આપીશું! 💰\n\n"
                    f"📝 *કૃપા કરી આ રીતે જવાબ આપો:*\n"
                    f"1️⃣ કઈ ફસલ ઉગાડવાના છો?\n"
                    f"2️⃣ કેટલા એકરમાં?\n\n"
                    f"✅ *ઉદાહરણ:* \"3 એકરમાં કપાસ\"\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"તમારા જવાબની રાહ છે! 🌾"
                ),
                "Malayalam": (
                    f"🙏 *നമസ്കാരം {farmer_name} ജി!*\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"ഞങ്ങൾ *{fpo_name}* ൻ്റെ ഭാഗമായി ആശയവിനിമയം ചെയ്യുന്നു.\n\n"
                    f"🌾 *{season} സീസണിലെ പ്രത്യേക പദ്ധതി* ആരംഭിച്ചിരിക്കുന്നു!\n\n"
                    f"ഇപ്പോൾ തന്നെ നിങ്ങളുടെ കൃഷി പ്ലാൻ അറിയിച്ചാൽ, "
                    f"നേരിട്ട് നിർമ്മാതാക്കളിൽ നിന്ന് വാങ്ങി *വലിയ ബൾക്ക് കിഴിവ്* ലഭ്യമാക്കും! 💰\n\n"
                    f"📝 *ദയവായി ഇങ്ങനെ മറുപടി നൽകുക:*\n"
                    f"1️⃣ ഏത് വിള കൃഷി ചെയ്യാൻ ഉദ്ദേശിക്കുന്നു?\n"
                    f"2️⃣ എത്ര ഏക്കറിൽ?\n\n"
                    f"✅ *ഉദാഹരണം:* \"3 ഏക്കർ നെല്ല്\"\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"നിങ്ങളുടെ മറുപടിക്കായി കാത്തിരിക്കുന്നു! 🌾"
                ),
                "Bengali": (
                    f"🙏 *নমস্কার {farmer_name} দাদা!*\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"আমরা *{fpo_name}* এর পক্ষ থেকে যোগাযোগ করছি।\n\n"
                    f"🌾 *{season} মৌসুমের বিশেষ প্রকল্প* শুরু হয়েছে!\n\n"
                    f"এখনই আপনার ফসলের পরিকল্পনা জানালে, সরাসরি প্রস্তুতকারকের কাছ থেকে "
                    f"বীজ ও সার কিনে আপনাকে *বড় বাল্ক ছাড়* দেওয়া হবে! 💰\n\n"
                    f"📝 *অনুগ্রহ করে এভাবে উত্তর দিন:*\n"
                    f"1️⃣ কোন ফসল চাষ করবেন?\n"
                    f"2️⃣ কত একরে?\n\n"
                    f"✅ *উদাহরণ:* \"৩ একর ধান\"\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"আপনার উত্তরের অপেক্ষায় আছি! 🌾"
                ),
            }
            fallback = SURVEY_FALLBACKS.get(language,
                f"🙏 *Hello {farmer_name} ji!*\n"
                f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                f"*{fpo_name}* is collecting demand for the *{season}* season.\n\n"
                f"Reply with your crop & acres to get bulk discounts! 💰\n"
                f"✅ Example: \"Cotton on 3 acres\"\n"
                f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                f"Waiting for your reply! 🌾"
            )
            if self.whatsapp_available:
                return self.whatsapp.send_message(phone_number, fallback)
            return {"success": False, "error": str(e), "message": fallback}

    def send_confirmation_receipt(self, farmer_name: str, phone_number: str, language: str, data: Dict, season: str = "Upcoming"):
        """Sends the detailed demand receipt with inputs and costs in the farmer's language."""
        language = self._normalize_language(language)

        prompt = f"""
        You are an empathetic FPO assistant. Generate a confirmation receipt.
        
        CRITICAL RULES:
        1. TARGET LANGUAGE: Translate the ENTIRE blueprint below into EXACTLY: {language}. Ensure the tone is respectful and encouraging.
        2. NO CODE TAGS: Output ONLY plain text with emojis.
        3. STRICT MATH: Use ONLY the exact numbers provided below. 
           🚨 IMPORTANT ALGORITHM: If any input (Urea, DAP, Potash, Pesticide, etc.) has a value of 0 or 0.0, you MUST completely DELETE that line from the output. Do not show it at all.

        FORMAT BLUEPRINT (Translate this entire structure into {language}):
        
        ✅ Thank you {farmer_name} ji!
        Your {season} crop plan is registered:

        🌾 Crop: [Translate '{data.get('crop_type', 'Crop')}' to {language}]
        📏 Area: {data.get('area_acres', 0)} Acres

        Required Materials:
        🌱 Seeds: {data.get('inputs', {}).get('seed_quantity_kg', 0)} kg
        💊 Urea: {data.get('inputs', {}).get('fertilizer_urea_kg', 0)} kg
        💊 DAP: {data.get('inputs', {}).get('fertilizer_dap_kg', 0)} kg
        💊 Potash: {data.get('inputs', {}).get('fertilizer_potash_kg', 0)} kg
        🧪 Pesticide: {data.get('inputs', {}).get('pesticide_requirement_liters', 0)} L
        
        💰 Total Estimated Cost: ₹{data.get('estimated_cost_inr', 0)}

        We will contact you for bulk ordering soon. 🙏
        """
        try:
            response = self.model.generate_content(prompt)
            message_body = response.text.replace('<Response>', '').replace('</Response>', '').strip()

            if self.whatsapp_available:
                return self.whatsapp.send_message(phone_number, message_body)
            return {"success": True, "message": message_body, "warning": "WhatsApp inactive"}
        except Exception as e:
            logger.error(f"Receipt Generation error: {e}")
            
            # Robust Programmatic Fallback
            fallback = (
                f"✅ Thank you {farmer_name}!\n"
                f"Crop: {data.get('crop_type', 'Crop')} | Area: {data.get('area_acres', 0)} Acres\n"
            )
            inputs = data.get('inputs', {})
            if inputs.get('seed_quantity_kg', 0) > 0: fallback += f"🌱 Seeds: {inputs.get('seed_quantity_kg')} kg\n"
            if inputs.get('fertilizer_urea_kg', 0) > 0: fallback += f"💊 Urea: {inputs.get('fertilizer_urea_kg')} kg\n"
            if inputs.get('fertilizer_dap_kg', 0) > 0: fallback += f"💊 DAP: {inputs.get('fertilizer_dap_kg')} kg\n"
            if inputs.get('fertilizer_potash_kg', 0) > 0: fallback += f"💊 Potash: {inputs.get('fertilizer_potash_kg')} kg\n"
            if inputs.get('pesticide_requirement_liters', 0) > 0: fallback += f"🧪 Pesticide: {inputs.get('pesticide_requirement_liters')} L\n"
            fallback += f"💰 Cost: ₹{data.get('estimated_cost_inr', 0)}\n🙏 We will contact you soon."

            if self.whatsapp_available:
                return self.whatsapp.send_message(phone_number, fallback)
            return {"success": False, "error": str(e), "message": fallback}

    def handle_general_query(
            self, query_text: str, farmer_name: str, language: str, phone_number: str,
            soil_type: str = "Loamy Soil", season: str = "KHARIF", crop: str = "Crop"
    ):
        """Responds to open-ended questions utilizing contextual memory."""
        language = self._normalize_language(language)

        prompt = f"""
        You are an expert, highly respectful FPO Agricultural Advisor. 
        Farmer Context: {farmer_name} | Soil: {soil_type} | Season: {season} | Current Crop: {crop}
        
        Farmer asks: "{query_text}"
        
        CRITICAL RULES:
        1. TARGET LANGUAGE: Respond in EXACTLY {language}. Ensure tone is highly polite and culturally respectful (like addressing an elder).
        2. NO CODE TAGS: Output ONLY plain text. No XML or <Response> tags.
        3. CONTEXTUAL EXPERTISE: Give specific, practical agricultural advice tailored to their `{soil_type}` and `{season}` instead of generic tips. Do not tell them to contact KVKs or external experts.
        
        Keep the response concise (max 3-4 sentences), highly professional, and directly answer the query.
        """
        try:
            response = self.model.generate_content(prompt)
            message_body = response.text.replace('<Response>', '').replace('</Response>', '').strip()

            if self.whatsapp_available:
                return self.whatsapp.send_message(phone_number, message_body)
            return {"success": True, "message": message_body, "warning": "WhatsApp inactive"}
        except Exception as e:
            logger.error(f"Query handling error: {e}")
            
            # More helpful, agentic fallback
            fallback = (
                f"Namaste {farmer_name} ji! 🙏\n"
                f"I am your AI Agricultural Assistant. I see you are asking about '{query_text}'.\n"
                f"I am currently experiencing a brief connection issue with our expert systems, "
                f"but I have noted your query and will provide a detailed answer as soon as I'm back online! 🌾"
            )
            if self.whatsapp_available:
                return self.whatsapp.send_message(phone_number, fallback)
            return {"success": False, "error": str(e), "message": fallback}