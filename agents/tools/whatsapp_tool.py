"""
Intelligent WhatsApp Tool - 2026 Edition
Primary communication bridge for Multi-Agent reasoning.
Supports UTF-8 regional scripts, media-rich responses, and templates.
"""
import os
import logging
import time
from typing import Optional, Dict, List
from dataclasses import dataclass
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException

logger = logging.getLogger("WhatsAppTool")

@dataclass
class WhatsAppMessage:
    """Standardized response for Java-Python inter-service communication."""
    to: str
    body: str
    media_url: Optional[str] = None
    message_id: Optional[str] = None
    status: Optional[str] = None
    error: Optional[str] = None

class WhatsAppTool:
    """
    Twilio-powered WhatsApp gateway.
    Optimized for high-engagement regional dialogue and automated surveys.
    """
    def __init__(
            self,
            account_sid: Optional[str] = None,
            auth_token: Optional[str] = None,
            from_number: Optional[str] = None
    ):
        self.account_sid = account_sid or os.getenv('TWILIO_ACCOUNT_SID')
        self.auth_token = auth_token or os.getenv('TWILIO_AUTH_TOKEN')
        self.from_number = from_number or os.getenv('TWILIO_WHATSAPP_NUMBER', 'whatsapp:+14155238886')

        if not self.account_sid or not self.auth_token:
            logger.warning("Twilio credentials missing. WhatsApp sending will be disabled.")
            self.client = None
        else:
            try:
                self.client = Client(self.account_sid, self.auth_token)
                logger.info("WhatsApp Tool initialized for 2026 MAS Deployment.")
            except Exception as e:
                logger.error(f"Twilio Client Init Failure: {str(e)}")
                self.client = None

    def send_message(self, to: str, body: str, media_url: Optional[str] = None) -> WhatsAppMessage:
        """
        Sends a WhatsApp message. Handles UTF-8 regional characters automatically.
        """
        if not self.client:
            logger.warning(f"Simulating WhatsApp message to {to} (Twilio Client not initialized). Body: {body}")
            return WhatsAppMessage(to=to, body=body, media_url=media_url, status='simulated')

        try:
            # Normalize E.164 format for WhatsApp
            if not to.startswith('whatsapp:'):
                to = f'whatsapp:+{to.strip("+")}'
            
            # Smartly chunk body to Twilio's strictly enforced 1600 character limit
            if len(body) > 1580:
                logger.warning(f"Message exceeded 1600 chars ({len(body)}). Chunking message into smaller parts.")
                chunks = []
                current_chunk = ""
                for line in body.split('\n'):
                    if len(current_chunk) + len(line) + 1 > 1500:
                        chunks.append(current_chunk)
                        current_chunk = line
                    else:
                        current_chunk += ('\n' + line) if current_chunk else line
                if current_chunk:
                    chunks.append(current_chunk)
            else:
                chunks = [body]

            last_message = None
            for i, chunk in enumerate(chunks):
                message_params = {
                    'from_': self.from_number,
                    'to': to,
                    'body': chunk
                }
                if media_url and i == 0:
                    message_params['media_url'] = [media_url]

                last_message = self.client.messages.create(**message_params)
                logger.info(f"WhatsApp SID {last_message.sid} sent to {to} (Chunk {i+1}/{len(chunks)})")
                
                if len(chunks) > 1:
                    time.sleep(1.5)  # Ensure ordered delivery on WhatsApp client

            return WhatsAppMessage(to=to, body=body, media_url=media_url, message_id=last_message.sid, status=last_message.status)

        except TwilioRestException as e:
            logger.error(f"Twilio API Error: {e.msg}")
            return WhatsAppMessage(to=to, body=body, status='failed', error=e.msg)

    def send_intelligent_receipt(self, to: str, farmer_name: str, crop: str, area: float, calculation: Dict, language: str = "hi"):
        """
        Generates a detailed receipt with emojis for the farmer.
        This confirms the demand extraction was successful.
        """
        #
        templates = {
            'hi': "✅ *मांग दर्ज की गई!*\nनमस्ते {name}, हमने आपकी {crop} की {area} एकड़ की मांग दर्ज कर ली है।\n\n📦 *अनुमानित आवश्यकता:*\n- बीज: {seeds}kg\n- यूरिया: {urea}kg\n- लागत: ₹{cost}",
            'mr': "✅ *मागणी नोंदवली गेली!*\nनमस्कार {name}, आम्ही तुमची {crop} ची {area} एकरची मागणी नोंदवली आहे।",
            'ta': "✅ *கோரிக்கை பதிவு செய்யப்பட்டது!*\nவணக்கம் {name}, உங்கள் {crop} கோரிக்கை {area} ஏக்கருக்கு பதிவு செய்யப்பட்டுள்ளது।"
        }

        template = templates.get(language, templates['hi'])
        body = template.format(
            name=farmer_name, crop=crop, area=area,
            seeds=calculation.get('seed_quantity_kg'),
            urea=calculation.get('fertilizer_urea_kg'),
            cost=calculation.get('estimated_cost_inr')
        )
        return self.send_message(to, body)

    def parse_incoming_payload(self, webhook_data: Dict) -> Dict:
        """Parses the raw Twilio webhook into a clean dictionary for the Coordinator."""
        return {
            'from': webhook_data.get('From', '').replace('whatsapp:', '').replace('+', ''),
            'body': webhook_data.get('Body', '').strip(),
            'media': [webhook_data.get(f'MediaUrl{i}') for i in range(int(webhook_data.get('NumMedia', 0)))]
        }