import logging
import os
import tempfile
import requests
import uuid
from gtts import gTTS
import google.generativeai as genai

logger = logging.getLogger("VoiceProcessor")

class VoiceProcessor:
    """
    Handles Bharat-VISTAAR Voice-to-Text and Text-to-Voice processing.
    Uses Google Gemini 1.5 for STT and gTTS for TTS.
    """
    def __init__(self):
        logger.info("Voice Processor Initialized (Gemini STT + gTTS)")
        
        # Ensure static audio directory exists for playing back TTS over WhatsApp
        self.audio_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "..", "api_gateway", "static", "audio")
        os.makedirs(self.audio_dir, exist_ok=True)
        
        # We need a Gemini model that supports audio natively
        model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
        self.model = genai.GenerativeModel(model_name)

    def download_and_transcribe(self, media_url: str, twilio_auth: tuple) -> str:
        """
        Downloads a voice note from Twilio, uploads it to Gemini, and transcribes it.
        """
        logger.info(f"Downloading audio from Twilio: {media_url}")
        
        # 1. Download Twilio media using their Basic Auth
        tmp_dir = tempfile.gettempdir()
        temp_audio_path = os.path.join(tmp_dir, f"inbound_{uuid.uuid4().hex}.ogg")
        
        try:
            response = requests.get(media_url, auth=twilio_auth, stream=True)
            response.raise_for_status()
            with open(temp_audio_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            logger.info(f"Audio downloaded to {temp_audio_path}. Uploading to Gemini...")
            
            # 2. Upload to Gemini File API with explicit mime_type for .ogg files
            audio_file = genai.upload_file(path=temp_audio_path, mime_type="audio/ogg")
            
            # 3. Transcribe using Gemini 1.5 Flash
            prompt = "Transcribe this audio clip exactly as spoken, in whatever Indian language is used (e.g., Telugu, Hindi, Marathi). Return only the transcript."
            result = self.model.generate_content([prompt, audio_file])
            
            transcript = result.text.strip()
            logger.info(f"Transcription successful: {transcript}")
            
            # Cleanup temp files
            genai.delete_file(audio_file.name)
            os.remove(temp_audio_path)
            
            return transcript
            
        except Exception as e:
            logger.error(f"Voice transcription failed: {str(e)}")
            if os.path.exists(temp_audio_path):
                os.remove(temp_audio_path)
            return ""

    def text_to_speech(self, text: str, language_code: str = 'en', base_url: str = "") -> str:
        """
        Takes text and generates an MP3 audio file using gTTS.
        Returns the public URL to the generated audio file.
        """
        logger.info(f"Generating TTS for language '{language_code}'...")
        try:
            # Map full language names to gTTS codes if necessary
            lang_map = {
                'telugu': 'te',
                'hindi': 'hi',
                'marathi': 'mr',
                'tamil': 'ta',
                'english': 'en'
            }
            gtts_lang = lang_map.get(language_code.lower(), 'hi') # Default to Hindi
            
            tts = gTTS(text=text, lang=gtts_lang, slow=False)
            
            filename = f"outbound_{uuid.uuid4().hex}.mp3"
            filepath = os.path.join(self.audio_dir, filename)
            
            tts.save(filepath)
            logger.info(f"TTS generated and saved to {filepath}")
            
            # Construct public URL for Twilio to access
            public_url = f"{base_url.rstrip('/')}/static/audio/{filename}"
            return public_url
            
        except Exception as e:
            logger.error(f"TTS Generation failed: {str(e)}")
            return None
