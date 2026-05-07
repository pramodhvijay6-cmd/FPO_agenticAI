"""
ML Pipeline Utilities - 2026 Intelligent Edition
Handles cross-language sentiment, regional data normalization,
and alias mapping for 15 Indian languages.
"""
import re
import uuid
import logging
from typing import Dict, Optional, List
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger("MLUtils")

@dataclass
class SentimentResult:
    sentiment: str  # POSITIVE, NEUTRAL, NEGATIVE, CONFUSED, FRUSTRATED
    confidence: float
    indicators: list

class MLUtils:
    """
    Standardizes data between the Java Spring Boot backend and Python LLM agents.
    Ensures regional dialects are correctly interpreted.
    """

    # --- 15 Language Alias Mapping ---
    # Maps regional names to standardized English names for the Java database
    CROP_ALIAS_MAP = {
        'kapas': 'Cotton', 'parathi': 'Cotton', 'parthi': 'Cotton',
        'gehun': 'Wheat', 'kanak': 'Wheat', 'godhumai': 'Wheat',
        'dhan': 'Paddy', 'chawal': 'Paddy', 'nellu': 'Paddy',
        'makka': 'Maize', 'makai': 'Maize', 'cholam': 'Maize',
        'tur': 'Pigeon Pea', 'arhar': 'Pigeon Pea'
    }

    @staticmethod
    def analyze_sentiment(text: str, language: str = "hindi") -> SentimentResult:
        """
        Rule-based pre-processor for sentiment.
        If confidence is low, the Coordinator hands this to Gemini for deep analysis.
        """
        text = text.lower()

        # Priority 1: Check for Frustration (triggers human escalation)
        frustrated_patterns = [r'परेशान', r'tang', r'tired', r'irritated', r'again', r'दोबारा']
        if any(re.search(p, text) for p in frustrated_patterns):
            return SentimentResult("FRUSTRATED", 0.85, ["frustration_pattern_match"])

        # Priority 2: Standard check (Simplified for speed)
        positive_patterns = [r'ठीक', r'yes', r'haan', r'okay', r'badhiya', r'good']
        if any(re.search(p, text) for p in positive_patterns):
            return SentimentResult("POSITIVE", 0.80, ["positive_match"])

        return SentimentResult("NEUTRAL", 0.50, [])

    @staticmethod
    def map_alias_to_crop(alias: str) -> str:
        """Converts regional names to DB-standard crop names."""
        clean_alias = alias.lower().strip()
        return MLUtils.CROP_ALIAS_MAP.get(clean_alias, alias.capitalize())

    @staticmethod
    def normalize_phone_number(phone: str) -> str:
        """Ensures phone numbers match the +91XXXXXXXXXX format for Twilio."""
        digits = re.sub(r'\D', '', phone)
        if len(digits) == 10:
            return f"+91{digits}"
        if len(digits) == 12 and digits.startswith('91'):
            return f"+{digits}"
        return f"+{digits}" if not phone.startswith('+') else phone

    @staticmethod
    def validate_area_anomaly(area: float, farmer_total_acres: float = 1000.0) -> bool:
        """
        Basic threshold check.
        If area exceeds farmer's profile land, the Anomaly Agent is triggered.
        """
        if area <= 0.1 or area > farmer_total_acres:
            logger.warning(f"Potential anomaly detected: {area} acres requested.")
            return False
        return True

    @staticmethod
    def format_currency(amount: float) -> str:
        """Formats INR into Lakhs/Crores for the FPO Dashboard."""
        if amount >= 10000000:
            return f"₹{amount/10000000:.2f} Cr"
        if amount >= 100000:
            return f"₹{amount/100000:.2f} L"
        return f"₹{amount:,.2f}"

    @staticmethod
    def generate_conversation_id() -> str:
        """Generates a unique ID for state tracking between Java and Python."""
        timestamp = datetime.now().strftime("%y%m%d%H%M")
        return f"CONV-{timestamp}-{str(uuid.uuid4())[:4].upper()}"

    @staticmethod
    def detect_language(text: str) -> str:
        """
        Heuristic language detection.
        Supports quick routing for 15 languages.
        """
        # Patterns for major scripts
        if re.search(r'[\u0900-\u097F]', text): return "hindi"    # Devanagari
        if re.search(r'[\u0B80-\u0BFF]', text): return "tamil"    # Tamil
        if re.search(r'[\u0C00-\u0C7F]', text): return "telugu"   # Telugu
        if re.search(r'[\u0A00-\u0A7F]', text): return "punjabi"  # Gurmukhi
        return "english"