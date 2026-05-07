import os
import re
import json
import logging
import google.generativeai as genai
from typing import Dict, List, Optional
from dataclasses import dataclass
from dotenv import load_dotenv

# Load API Key from .env
base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
load_dotenv(os.path.join(base_dir, ".env"))
genai.configure(api_key=os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY"))

@dataclass
class ParsedIntent:
    crop_type: str
    area_acres: float
    confidence_score: float
    detected_intent: str
    language: str
    sentiment: str
    variety: str
    explanation: str

class IntentParser:
    """
    Intelligent Intent Parser with robust multilingual support.
    Uses Gemini with strict JSON extraction + keyword-based fallback.
    """
    def __init__(self):
        api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
        if not api_key:
            logging.error("No Gemini API key found in GOOGLE_API_KEY or GEMINI_API_KEY")
        genai.configure(api_key=api_key)
        
        model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
        self.model = genai.GenerativeModel(model_name)
        self.logger = logging.getLogger("IntentParser")

        # Multilingual Crop Keywords → English name
        self.CROP_KEYWORDS = {
            # Telugu
            "వరి": "Rice", "వరిలు": "Rice", "ధాన్యం": "Rice",
            "పత్తి": "Cotton", "మొక్కజొన్న": "Maize", "మిర్చి": "Chilli",
            "వేరుశనగ": "Groundnut", "సోయా": "Soybean", "చెరకు": "Sugarcane",
            # Hindi
            "धान": "Rice", "चावल": "Rice", "कपास": "Cotton",
            "मक्का": "Maize", "गेहूं": "Wheat", "सोयाबीन": "Soybean",
            "मिर्च": "Chilli", "गन्ना": "Sugarcane",
            # Tamil
            "நெல்": "Rice", "பருத்தி": "Cotton", "மக்காச்சோளம்": "Maize",
            "கோதுமை": "Wheat", "மிளகாய்": "Chilli",
            # Marathi
            "भात": "Rice", "कापूस": "Cotton", "मका": "Maize",
            "गहू": "Wheat", "सोयाबीन": "Soybean",
            # English (lowercase)
            "paddy": "Rice", "rice": "Rice", "cotton": "Cotton",
            "maize": "Maize", "wheat": "Wheat", "soybean": "Soybean",
            "chilli": "Chilli", "groundnut": "Groundnut",
            "sugarcane": "Sugarcane", "tomato": "Tomato",
            "vari": "Rice", "paddy": "Rice", "rice": "Rice",
        }

        # Multilingual number words
        self.NUMBER_MAP = {
            "ఒక": 1, "రెండు": 2, "మూడు": 3, "నాలుగు": 4, "అయిదు": 5,
            "ఐదు": 5, "ఆరు": 6, "ఏడు": 7, "ఎనిమిది": 8, "పది": 10,
            "एक": 1, "दो": 2, "तीन": 3, "चार": 4, "पांच": 5,
            "छह": 6, "सात": 7, "आठ": 8, "नौ": 9, "दस": 10,
            "ஒன்று": 1, "இரண்டு": 2, "மூன்று": 3, "நான்கு": 4,
            "ஐந்து": 5, "ஆறு": 6, "பத்து": 10,
        }

    def _extract_json(self, raw: str) -> dict:
        """Robustly extract JSON from any Gemini response format."""
        # Strip markdown code fences
        cleaned = re.sub(r'```(?:json)?', '', raw).replace('```', '').strip()
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            pass
        # Search for JSON object anywhere in response
        match = re.search(r'\{[^{}]+\}', cleaned, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass
        return {}

    def _keyword_fallback(self, text: str) -> ParsedIntent:
        """Keyword-based fallback parser for multilingual crop/area detection."""
        crop = "Unknown"
        area = 0.0

        # Detect crop
        for keyword, english_name in self.CROP_KEYWORDS.items():
            if keyword in text or keyword in text.lower():
                crop = english_name
                break

        # Extract digits first
        digit_match = re.search(r'(\d+(?:\.\d+)?)', text)
        if digit_match:
            area = float(digit_match.group(1))
        else:
            for word, val in self.NUMBER_MAP.items():
                if word in text:
                    area = float(val)
                    break

        # Detect language from script ranges
        if any('\u0C00' <= c <= '\u0C7F' for c in text):
            lang = "Telugu"
        elif any('\u0900' <= c <= '\u097F' for c in text):
            lang = "Hindi"
        elif any('\u0B80' <= c <= '\u0BFF' for c in text):
            lang = "Tamil"
        else:
            lang = "English"

        confidence = 0.85 if crop != "Unknown" and area > 0 else 0.0
        self.logger.info(f"Keyword fallback result: crop={crop}, area={area}, lang={lang}")
        return ParsedIntent(
            crop_type=crop, area_acres=area, confidence_score=confidence,
            detected_intent="planning" if crop != "Unknown" else "unknown",
            language=lang, sentiment="POSITIVE",
            variety="Standard",
            explanation=f"Keyword fallback detected: {crop}, {area} acres"
        )

    def parse(self, text: str, language: str = "auto") -> ParsedIntent:
        """
        Extracts agricultural intent from any Indian language message.
        Uses Gemini with robust JSON parsing, then keyword fallback if needed.
        """
        prompt = (
            'You are an FPO agricultural data extractor. '
            'Analyze this farmer message and extract data.\n\n'
            f'Message: "{text}"\n\n'
            'Rules:\n'
            '1. Translate crop name to English (e.g., "వరి"->Paddy, "धान"->Paddy, "நெல்"->Paddy)\n'
            '2. Convert area to acres (1 hectare=2.47 acres, 1 bigha=0.625 acres)\n'
            '3. Detect exact language (Telugu/Hindi/Tamil/Marathi/Kannada/English etc.)\n\n'
            'Respond with ONLY this JSON (no markdown, no explanation):\n'
            '{"crop":"Paddy","area":3.0,"variety":"Sona Masoori","intent":"planning","sentiment":"POSITIVE",'
            '"confidence":0.9,"language":"Telugu","explanation":"Farmer wants to grow paddy on 3 acres"}'
        )

        try:
            response = self.model.generate_content(prompt)
            data = self._extract_json(response.text)

            crop = data.get('crop', 'Unknown')
            area = float(data.get('area', 0.0))

            if data and crop and crop.lower() not in ('unknown', 'none', ''):
                self.logger.info(f"Gemini parsed: crop={crop}, area={area}, lang={data.get('language')}")
                return ParsedIntent(
                    crop_type=crop,
                    area_acres=area,
                    confidence_score=float(data.get('confidence', 0.85)),
                    detected_intent=data.get('intent', 'planning'),
                    language=data.get('language', language),
                    sentiment=data.get('sentiment', 'POSITIVE'),
                    variety=data.get('variety', 'Standard'),
                    explanation=data.get('explanation', '')
                )
            else:
                self.logger.warning("Gemini returned empty/unknown crop — using keyword fallback")
                return self._keyword_fallback(text)

        except Exception as e:
            self.logger.error(f"Gemini error: {e} — using keyword fallback")
            return self._keyword_fallback(text)


# Test locally
if __name__ == "__main__":
    parser = IntentParser()

    tests = [
        ("Telugu paddy", "3 ఎకరాల్లో వరి పండించాలనుకుంటున్నాను"),
        ("Marathi cotton", "मी या हंगामात ५ एकर कापूस लावणार आहे"),
        ("Hindi paddy",  "मुझे 4 एकर में धान उगाना है"),
        ("Tamil rice",   "3 ஏக்கர் நெல் விவசாயம் செய்ய விரும்புகிறேன்"),
    ]
    for label, msg in tests:
        r = parser.parse(msg)
        print(f"[{label}] crop={r.crop_type} area={r.area_acres} lang={r.language} conf={r.confidence_score}")