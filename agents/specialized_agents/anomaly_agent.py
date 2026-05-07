import logging
import os
from typing import Dict, List
from ml_pipeline.calculator.demand_calculator import DemandCalculator

logger = logging.getLogger("AnomalyAgent")

class AnomalyAgent:
    """
    Intelligent Guardrail Agent
    Detects land-size discrepancies, unsupported crops, and low-confidence AI parsing.
    """

    # FIX: Updated to accept URLs from Coordinator and initialize internal calculator
    def __init__(self, ml_api_url: str = None, backend_api_url: str = None):
        self.ml_api_url = ml_api_url or os.getenv("ML_SERVICE_URL", "http://localhost:8000")
        self.backend_api_url = backend_api_url or os.getenv("BACKEND_API_URL", "http://localhost:8080/api")

        # Initialize Core Engines
        self.calculator = DemandCalculator()

        # Thresholds for the 2026 Season
        self.max_allowed_acres = 50.0
        self.min_ai_confidence = 0.65
        self.supported_crops = self.calculator.get_supported_crops()

    def check_demand_anomalies(self, demand: Dict) -> Dict:
        """
        Analyzes a demand record for red flags.
        """
        anomalies = []
        severity = "NORMAL"

        # 1. Land Area Check (Geo-Economic Guardrail)
        area = demand.get('plannedAreaAcres', 0)
        if area > self.max_allowed_acres:
            anomalies.append({
                'type': 'EXCESSIVE_AREA',
                'details': f"Area of {area} acres is unusually high for a single member.",
                'severity': 'HIGH'
            })
            severity = "HIGH"

        # 2. AI Logic Check (NLP Reliability)
        confidence = demand.get('confidenceScore', 1.0)
        if confidence < self.min_ai_confidence:
            anomalies.append({
                'type': 'LOW_CONFIDENCE',
                'details': "The AI agent is unsure about the regional dialect interpretation.",
                'severity': 'MEDIUM'
            })
            if severity != "HIGH": severity = "MEDIUM"

        # 3. Crop Validation
        crop = demand.get('cropType')
        if crop not in self.supported_crops:
            anomalies.append({
                'type': 'UNSUPPORTED_CROP',
                'details': f"Crop '{crop}' is not in the FPO's authorized procurement list.",
                'severity': 'LOW'
            })

        return {
            'is_safe': len(anomalies) == 0,
            'risk_level': severity,
            'anomalies': anomalies,
            'requires_admin_review': severity in ['HIGH', 'MEDIUM']
        }

    def validate_identity_integrity(self, farmer_data: Dict, session_history: List) -> bool:
        """
        Checks for duplicate conversation patterns (Bot-spam or Fraud).
        """
        if len(session_history) > 10: # Excessive turns for a simple survey
            logger.warning(f"Spam pattern detected for Farmer {farmer_data.get('id')}")
            return False
        return True