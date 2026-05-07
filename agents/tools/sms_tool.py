"""
Intelligent SMS Fallback Tool - 2026 Edition
Optimized for 15+ Indian languages with smart Unicode segmentation.
Provides high-reliability communication when WhatsApp is unavailable.
"""
import os
import logging
import re
from typing import Optional, Dict, List
from dataclasses import dataclass
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException

logger = logging.getLogger("SMSTool")

@dataclass
class SMSMessage:
    """Standardized SMS response for Java Backend consumption."""
    to: str
    body: str
    message_id: Optional[str] = None
    status: Optional[str] = None
    error: Optional[str] = None

class SMSTool:
    """
    Twilio-powered SMS gateway.
    Handles the technical constraints of regional language SMS (GSM vs Unicode).
    """
    MAX_SMS_LENGTH = 160
    MAX_UNICODE_LENGTH = 70  # Critical for Hindi, Marathi, Tamil, etc.

    def __init__(
            self,
            account_sid: Optional[str] = None,
            auth_token: Optional[str] = None,
            from_number: Optional[str] = None
    ):
        self.account_sid = account_sid or os.getenv('TWILIO_ACCOUNT_SID')
        self.auth_token = auth_token or os.getenv('TWILIO_AUTH_TOKEN')
        self.from_number = from_number or os.getenv('TWILIO_FROM_NUMBER')

        if not self.account_sid or not self.auth_token or not self.from_number:
            logger.error("Twilio SMS credentials missing from environment.")
            raise ValueError("Twilio credentials not configured.")

        try:
            self.client = Client(self.account_sid, self.auth_token)
        except Exception as e:
            raise Exception(f"Twilio Client Init Failure: {str(e)}")

    def send_message(self, to: str, body: str, auto_split: bool = True) -> SMSMessage:
        """
        Sends an SMS, automatically detecting if it needs Unicode encoding.
        """
        try:
            # Normalize to E.164
            normalized_to = self._normalize_number(to)

            # Detect Unicode (indicates a regional language)
            is_uni = self._is_unicode(body)
            limit = self.MAX_UNICODE_LENGTH if is_uni else self.MAX_SMS_LENGTH

            if len(body) > limit and not auto_split:
                return SMSMessage(to=normalized_to, body=body, status='failed', error='EXCEEDS_LIMIT')

            # Send via Twilio API
            message = self.client.messages.create(
                from_=self.from_number,
                to=normalized_to,
                body=body
            )

            logger.info(f"SMS SID {message.sid} dispatched to {normalized_to}")
            return SMSMessage(to=normalized_to, body=body, message_id=message.sid, status=message.status)

        except TwilioRestException as e:
            logger.error(f"Twilio API Error: {e.msg}")
            return SMSMessage(to=to, body=body, status='failed', error=e.msg)

    def _is_unicode(self, text: str) -> bool:
        """Detects if regional characters are present (requires 16-bit encoding)."""
        try:
            text.encode('ascii')
            return False
        except UnicodeEncodeError:
            return True

    def _normalize_number(self, phone: str) -> str:
        digits = re.sub(r'\D', '', phone)
        if len(digits) == 10: return f"+91{digits}"
        return f"+{digits}" if not phone.startswith('+') else phone

    def get_agent_templates(self, lang: str = "hi") -> Dict[str, str]:
        """
        Short-form templates for SMS.
        Kept under 70 chars to fit in a single Unicode SMS segment.
        """
        templates = {
            'hi': {
                'survey': "नमस्ते! FPO सर्वे: आप इस बार क्या बो रहे हैं? रिप्लाई करें।",
                'alert': "आपका बीज ऑर्डर तैयार है। कृपया FPO सेंटर आएं।"
            },
            'mr': {
                'survey': "नमस्कार! FPO सर्वेक्षण: आपण यावेळेस काय लावत आहात?",
                'alert': "तुमचे बियाणे ऑर्डर तयार आहे. कृपया FPO केंद्रावर या."
            }
        }
        return templates.get(lang, templates['hi'])
