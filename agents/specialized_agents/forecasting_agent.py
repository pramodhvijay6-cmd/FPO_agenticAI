import requests
import logging
import os
import json
import google.generativeai as genai
from typing import Dict, Optional
from datetime import datetime, timedelta
from dotenv import load_dotenv
from ml_pipeline.nlp.intent_parser import IntentParser
from ml_pipeline.calculator.demand_calculator import DemandCalculator
from ml_pipeline.utils import MLUtils

# Robust .env loading from project root
base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
load_dotenv(os.path.join(base_dir, ".env"))

logger = logging.getLogger("ForecastingAgent")

class ForecastingAgent:
    def __init__(self, ml_api_url: str = None, backend_api_url: str = None):
        self.ml_api_url = ml_api_url or os.getenv("ML_SERVICE_URL", "http://localhost:8000")
        self.backend_api_url = backend_api_url or os.getenv("BACKEND_API_URL", "http://localhost:8080/api")
        self.api_key = os.getenv("ML_SERVICE_API_KEY", "backend-key-67890")

        self.intent_parser = IntentParser()
        self.calculator = DemandCalculator()
        self.ml_utils = MLUtils()

    # Language normalization map (same as OutreachAgent for consistency)
    LANGUAGE_MAP = {
        "HINDI": "Hindi", "ENGLISH": "English", "MARATHI": "Marathi",
        "TAMIL": "Tamil", "TELUGU": "Telugu", "PUNJABI": "Punjabi",
        "KANNADA": "Kannada", "GUJARATI": "Gujarati", "BENGALI": "Bengali",
        "MALAYALAM": "Malayalam", "ODIA": "Odia",
    }

    def _normalize_language(self, language: str) -> str:
        if not language:
            return "Hindi"
        return self.LANGUAGE_MAP.get(language.upper().strip(), language.title())

    def _generate_whatsapp_receipt(self, language: str, crop: str, acres: float, math: object, soil_type: str = "Loamy", season: str = "KHARIF", variety: str = "Standard") -> str:
        """Uses Gemini to format exact math into an enterprise-grade, localized, and highly structured WhatsApp digital invoice."""
        language = self._normalize_language(language)
 
        # Pre-compute input data for both prompt and fallback
        item_quants = getattr(math, 'itemized_quantities', {})
        item_costs  = getattr(math, 'itemized_costs', {})
        cost        = getattr(math, 'estimated_cost_inr', 0)
        market      = round(cost * 1.15)
        savings     = round(market - cost)

        prompt = f"""
        You are an intelligent FPO (Farmer Producer Organization) Agronomist. 
        Generate a highly professional, respectful, and structured WhatsApp digital receipt and advisory document.
        
        CRITICAL RULES:
        1. TARGET LANGUAGE: Translate the ENTIRE blueprint into EXACTLY: {language}. Ensure the tone is empathetic, respectful, and culturally appropriate for a farmer in India.
        2. STRUCTURE: You MUST use the exact line breaks, bolding (*text*), emojis, and the dashed dividers (➖➖➖➖➖➖) shown below.
        3. STRICT DATA: Use ONLY the exact calculated numbers provided below. 
           🚨 IMPORTANT: If a calculated input value is 0 or 0.0 (like Potash or Pesticide), COMPLETELY REMOVE that specific line from the "APPROVED INPUT PRESCRIPTION" section. Do not print "0 kg". 🚨
        4. CALCULATIONS: For the "Market Value", multiply the Estimated Cost by 1.15. For "FPO Savings", subtract the Estimated Cost from the Market Value.
        5. LENGTH LIMIT: The final generated text MUST be strictly under 1400 characters to fit within SMS and WhatsApp limits. Be extremely concise. Keep explanations under 2 bullet points.

        CALCULATED DATA:
        - Crop: {crop}
        - Variety: {variety}
        - Area: {acres} Acres
        - Itemized Quantities: {json.dumps(item_quants)}
        - Itemized Costs: {json.dumps(item_costs)}
        - Seed Treatment: {getattr(math, 'seed_treatment', 'None')}
        - Herbicides: {json.dumps(getattr(math, 'herbicides', {}))}
        - Specific Pesticides: {json.dumps(getattr(math, 'specific_pesticides', {}))}
        - Fertilizer Schedule: {json.dumps(getattr(math, 'fertilizer_splits', {}))}
        - Estimated Cost (FPO Price): ₹{cost}
        - Agronomic Reasoning: {", ".join(getattr(math, 'reasoning', []))}

        FORMAT BLUEPRINT (Translate this entire structure into {language}):
        
        🏢 *OFFICIAL FPO DEMAND RECEIPT*
        📅 *Date:* {datetime.now().strftime('%B %Y')}
        🆔 *Registration:* FPO-2026-{datetime.now().strftime('%H%M')}
        ➖➖➖➖➖➖➖➖➖➖➖➖
        
        🌾 *FARMER CROP PROFILE*
        • *Crop:* [Translate '{crop}']
        • *Variety:* {variety}
        • *Area:* {acres} Acres
        ➖➖➖➖➖➖➖➖➖➖➖➖

        📦 *APPROVED INPUT PRESCRIPTION*
        [List EVERY item from Itemized Quantities with its calculated value and unit, e.g., 🌱 Seeds: X kg, 💊 Urea: Y kg]
        ➖➖➖➖➖➖➖➖➖➖➖➖

        🧪 *CROP PROTECTION & TREATMENT*
        🛡️ *Seed Treatment:* [Translate '{getattr(math, "seed_treatment", "None")}']
        🌿 *Herbicides:* [List specific Pre/Post emergence products from math.herbicides]
        🐛 *Pest Control:* [List specific products for Stem Borer/BPH/etc. from math.specific_pesticides]
        ➖➖➖➖➖➖➖➖➖➖➖➖

        💰 *DETAILED PRICE BREAKDOWN* (Use local currency symbols)
        [List each item from itemized_costs with its price]
        ➖➖➖➖➖➖➖➖➖➖➖➖

        💳 *FINANCIAL ESTIMATE & SAVINGS*
        ❌ *Standard Market Value:* ₹[Calculated Market Value]
        ✅ *FPO Bulk Price:* *₹{cost}*
        🎉 *Your Estimated Savings:* *₹[Calculated FPO Savings]*
        ➖➖➖➖➖➖➖➖➖➖➖➖

        🔬 *EXPERT AGRONOMY SCHEDULE*
        [Translate and format the provided Agronomic Reasoning into a timeline/bullet points, especially the Fertilizer Schedule]
        ➖➖➖➖➖➖➖➖➖➖➖➖

        📋 *NEXT STEPS*
        1️⃣ Our procurement team is aggregating bulk orders.
        2️⃣ You will receive payment instructions shortly.
        3️⃣ Inputs will be delivered to the local godown.

        🙏 *Thank you for growing with our FPO!*
        """
        try:
            model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt)
            clean_text = response.text.replace('<Response>', '').replace('</Response>', '').strip()
            return clean_text
        except Exception as e:
            logger.error(f"Receipt Generation Error: {e}")

            def dynamic_input_lines(lang_map):
                lines = ""
                emoji_map = {"Seeds": "🌱", "Urea": "💊", "DAP": "💊", "Potash": "💊", "MOP": "💊", "Pesticides": "🧪", "Zinc Sulphate": "💊"}
                for name, qty in item_quants.items():
                    if qty <= 0: continue
                    emoji = emoji_map.get(name, "📦")
                    label = lang_map.get(name, name)
                    unit = "kg" if name != "Pesticides" and "Liters" not in name else "L"
                    cost_val = item_costs.get(name, 0)
                    lines += f"{emoji} *{label}:* {qty} {unit} ➖ ₹{cost_val}\n"
                
                # Add services like Herbicides or Pest Control that only have costs, no fixed mass
                srv_emoji = {"Herbicides": "🌿", "Pest Control": "🐛"}
                for name, cost_val in item_costs.items():
                    if name not in item_quants and cost_val > 0:
                        emoji = srv_emoji.get(name, "🛡️")
                        label = lang_map.get(name, name)
                        lines += f"{emoji} *{label}:* (Estimated) ➖ ₹{cost_val}\n"
                return lines

            RECEIPT_FALLBACKS = {
                "Telugu": (
                    f"🏢 *అధికారిక FPO డిమాండ్ రసీదు*\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"🌾 *పంట:* {crop} | 📏 *విస్తీర్ణం:* {acres} ఎకరాలు\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"📦 *ఇన్‌పుట్ ప్రిస్క్రిప్షన్*\n"
                    + dynamic_input_lines({"Seeds": "విత్తనాలు", "Urea": "యూరియా", "DAP": "డీఏపీ", "Potash": "పొటాష్", "MOP": "పొటాష్", "Pesticides": "పురుగుమందు"}) +
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"💳 *ఆర్థిక అంచనా*\n"
                    f"❌ *మార్కెట్ ధర:* ₹{market}\n"
                    f"✅ *FPO బల్క్ ధర:* *₹{cost}*\n"
                    f"🎉 *మీ పొదుపు:* *₹{savings}*\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"📋 *తదుపరి చర్యలు*\n"
                    f"1️⃣ మా కొనుగోలు బృందం బల్క్ ఆర్డర్‌లు సేకరిస్తోంది\n"
                    f"2️⃣ త్వరలో చెల్లింపు సూచనలు అందుతాయి\n"
                    f"3️⃣ ఇన్‌పుట్‌లు స్థానిక గోదాముకు డెలివరీ చేయబడతాయి\n"
                    f"🙏 *మా FPOతో పండించినందుకు ధన్యవాదాలు!*"
                ),
                "Hindi": (
                    f"🏢 *आधिकारिक FPO मांग रसीद*\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"🌾 *फसल:* {crop} | 📏 *क्षेत्र:* {acres} एकड़\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"📦 *इनपुट प्रिस्क्रिप्शन*\n"
                    + dynamic_input_lines({"Seeds": "बीज", "Urea": "यूरिया", "DAP": "डीएपी", "Potash": "पोटाश", "MOP": "पोटाश", "Pesticides": "कीटनाशक"}) +
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"💳 *वित्तीय अनुमान*\n"
                    f"❌ *बाजार मूल्य:* ₹{market}\n"
                    f"✅ *FPO बल्क मूल्य:* *₹{cost}*\n"
                    f"🎉 *आपकी बचत:* *₹{savings}*\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"📋 *अगले कदम*\n"
                    f"1️⃣ हमारी टीम बल्क ऑर्डर जमा कर रही है\n"
                    f"2️⃣ जल्द ही भुगतान निर्देश मिलेंगे\n"
                    f"3️⃣ इनपुट स्थानीय गोदाम में डिलीवर किए जाएंगे\n"
                    f"🙏 *हमारे FPO के साथ खेती के लिए धन्यवाद!*"
                ),
                "Tamil": (
                    f"🏢 *அதிகாரப்பூர்வ FPO தேவை ரசீது*\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"🌾 *பயிர்:* {crop} | 📏 *பரப்பளவு:* {acres} ஏக்கர்\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"📦 *இன்புட் பட்டியல்*\n"
                    + dynamic_input_lines({"Seeds": "விதைகள்", "Urea": "யூரியா", "DAP": "டிஏபி", "Potash": "பொட்டாஷ்", "MOP": "பொட்டாஷ்", "Pesticides": "பூச்சிக்கொல்லி"}) +
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"💳 *நிதி மதிப்பீடு*\n"
                    f"❌ *சந்தை மதிப்பு:* ₹{market}\n"
                    f"✅ *FPO மொத்த விலை:* *₹{cost}*\n"
                    f"🎉 *உங்கள் சேமிப்பு:* *₹{savings}*\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"📋 *அடுத்த படிகள்*\n"
                    f"1️⃣ எங்கள் குழு மொத்த ஆர்டர்களை தொகுக்கிறது\n"
                    f"2️⃣ விரைவில் கட்டண விவரங்கள் வரும்\n"
                    f"3️⃣ இடுபொருட்கள் உள்ளூர் கிடங்கில் வழங்கப்படும்\n"
                    f"🙏 *எங்கள் FPOவுடன் விவசாயம் செய்ததற்கு நன்றி!*"
                ),
                "Marathi": (
                    f"🏢 *अधिकृत FPO मागणी पावती*\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"🌾 *पीक:* {crop} | 📏 *क्षेत्र:* {acres} एकर\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"📦 *इनपुट प्रिस्क्रिप्शन*\n"
                    + dynamic_input_lines({"Seeds": "बियाणे", "Urea": "युरिया", "DAP": "डीएपी", "Potash": "पोटॅश", "MOP": "पोटॅश", "Pesticides": "कीटकनाशक"}) +
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"💳 *आर्थिक अंदाज*\n"
                    f"❌ *बाजार मूल्य:* ₹{market}\n"
                    f"✅ *FPO बल्क दर:* *₹{cost}*\n"
                    f"🎉 *तुमची बचत:* *₹{savings}*\n"
                    f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                    f"📋 *पुढील पावले*\n"
                    f"1️⃣ आमची टीम बल्क ऑर्डर एकत्र करत आहे\n"
                    f"2️⃣ लवकरच पेमेंट सूचना येतील\n"
                    f"3️⃣ इनपुट स्थानिक गोदामात वितरित केले जातील\n"
                    f"🙏 *आमच्या FPO सोबत शेती केल्याबद्दल धन्यवाद!*"
                ),
            }
            # For languages not in dict, use a clean multi-lingual English receipt
            fallback = RECEIPT_FALLBACKS.get(language, (
                f"🏢 *OFFICIAL FPO DEMAND RECEIPT*\n"
                f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                f"🌾 *Crop:* {crop} | 📏 *Area:* {acres} Acres\n"
                f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                f"📦 *INPUT PRESCRIPTION*\n"
                + dynamic_input_lines({}) +
                f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                f"💳 *FINANCIAL ESTIMATE*\n"
                f"❌ *Market Value:* ₹{market}\n"
                f"✅ *FPO Bulk Price:* *₹{cost}*\n"
                f"🎉 *Your Savings:* *₹{savings}*\n"
                f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
                f"📋 *NEXT STEPS*\n"
                f"1️⃣ Our team is aggregating bulk orders\n"
                f"2️⃣ Payment instructions will follow shortly\n"
                f"3️⃣ Inputs will be delivered to your local godown\n"
                f"🙏 *Thank you for farming with our FPO!*"
            ))
            return fallback

    def check_weather_forecast(self, lat: float, lon: float, target_date: str) -> float:
        """
        Fetches the precipitation sum (in mm) from Open-Meteo for a specific target_date (YYYY-MM-DD).
        """
        try:
            url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&daily=precipitation_sum&timezone=auto"
            resp = requests.get(url, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                daily = data.get("daily", {})
                times = daily.get("time", [])
                precip = daily.get("precipitation_sum", [])
                
                if target_date in times:
                    index = times.index(target_date)
                    return precip[index]
        except Exception as e:
            logger.error(f"Weather API Error: {e}")
        return 0.0

    def generate_proactive_weather_warning(self, lat: float, lon: float, task_name: str, target_date: str) -> Optional[str]:
        """
        Checks for heavy rain around the target date. 
        If precipitation > 10mm, generates a proactive warning to postpone the task.
        """
        precip_mm = self.check_weather_forecast(lat, lon, target_date)
        if precip_mm > 10.0:
            prompt = f"""
            You are an expert FPO agricultural agent. 
            A farmer is scheduled to perform '{task_name}' on {target_date}.
            However, our weather API predicts {precip_mm}mm of heavy rain on that day.
            Write a short, professional, and proactive SMS warning in English (max 2 sentences).
            Format it exactly like this example: 
            "Heavy rain expected on {target_date}. Postpone your {task_name} application to prevent runoff and save costs."
            Do not include any other text or greetings, just the warning message.
            """
            try:
                model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
                model = genai.GenerativeModel(model_name)
                response = model.generate_content(prompt)
                return response.text.replace('<Response>', '').replace('</Response>', '').strip()
            except Exception as e:
                logger.error(f"Proactive Warning Generation Error: {e}")
                return f"⚠️ Heavy rain ({precip_mm}mm) expected on {target_date}. Please postpone your {task_name} application to prevent runoff."
        return None

    def process_farmer_response(
            self, farmer_id: int, response_text: str, language: str = "auto",
            soil_type: str = "Loamy Soil", season: str = "KHARIF", year: int = 2026,
            conversation_id: Optional[str] = None
    ) -> Dict:
        try:
            logger.info(f"Agent reasoning for Farmer {farmer_id} input: '{response_text}'")

            # Step 1: Parse intent (Extracts crop, acres, and detects language)
            intent = self.intent_parser.parse(response_text, language)

            if intent.crop_type == "Unknown" or intent.area_acres <= 0:
                return {
                    'success': False,
                    'recommendation': 'ASK_CLARIFYING_QUESTION',
                    'sentiment': getattr(intent, 'sentiment', 'NEUTRAL'),
                    'explanation': "Agent could not identify crop or area clearly."
                }

            # Step 2: Calculate the exact math
            demand_math = self.calculator.calculate(
                crop_type=intent.crop_type, 
                area_acres=intent.area_acres, 
                soil_type=soil_type,
                crop_variety=intent.variety
            )

            # Step 3: Generate the beautiful WhatsApp receipt using the calculated math
            localized_receipt = self._generate_whatsapp_receipt(
                language=intent.language,
                crop=intent.crop_type,
                acres=intent.area_acres,
                math=demand_math,
                variety=intent.variety
            )

            # Step 4: Sync to Java Backend (NON-BLOCKING - receipt is always sent regardless)
            headers = {"X-API-Key": self.api_key}
            payload = {
                'farmerId': farmer_id,
                'farmerResponse': response_text,
                'cropType': intent.crop_type,
                'plannedAreaAcres': intent.area_acres,
                'confidenceScore': intent.confidence_score,
                'explanation': intent.explanation,
                'season': season,
                'year': year,
                'conversationId': conversation_id
            }

            try:
                backend_resp = requests.post(
                    f"{self.backend_api_url}/demands/from-survey", json=payload, headers=headers, timeout=15
                )
                if backend_resp.status_code not in [200, 201]:
                    logger.warning(f"DB save returned {backend_resp.status_code} — receipt still delivered to farmer.")
            except Exception as db_err:
                logger.error(f"DB sync failed (non-blocking): {db_err}")

            # Always return success with receipt so Coordinator sends it to the farmer
            return {
                'success': True,
                'crop_type': intent.crop_type,
                'area_acres': intent.area_acres,
                'inputs': demand_math.__dict__,
                'estimated_cost_inr': getattr(demand_math, 'estimated_cost_inr', 0),
                'sentiment': intent.sentiment,
                'localized_advice': localized_receipt,
                'recommendation': self._get_next_action(intent.confidence_score, intent.sentiment)
            }

        except Exception as e:
            logger.error(f"Forecasting Critical Failure: {e}")
            return {'success': False, 'error': str(e)}

    def _get_next_action(self, confidence: float, sentiment: str) -> str:
        if sentiment == "FRUSTRATED": return "ESCALATE_TO_HUMAN"
        return "SEND_RECEIPT" if confidence >= 0.75 else "ASK_FOR_CONFIRMATION"