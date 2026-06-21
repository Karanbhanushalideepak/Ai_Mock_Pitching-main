# enhanced_text_to_speech.py
import os
import logging
import json
from typing import Optional, Dict
from google.oauth2 import service_account
from google.cloud import texttospeech
import requests
import io

# Configure logging
logger = logging.getLogger(__name__)

# ElevenLabs voice configurations for different personas
ELEVENLABS_PERSONA_VOICES = {
    "skeptical": {
        "voice_id": "tKZQTIqwDrPzLv6MrPxF",  # Rachel - Professional, authoritative female voice
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": 0.75,
            "similarity_boost": 0.75,
            "style": 0.0,
            "use_speaker_boost": True
        }
    },
    "technical": {
        "voice_id": "3gsg3cxXyFLcGIfNbM6C",  # Drew - Enthusiastic male voice
        "model_id": "eleven_multilingual_v2", 
        "voice_settings": {
            "stability": 0.65,
            "similarity_boost": 0.80,
            "style": 0.2,
            "use_speaker_boost": True
        }
    },
    "friendly": {
        "voice_id": "wlmwDR77ptH6bKHZui0l",  # Bella - Warm, friendly female voice
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": 0.70,
            "similarity_boost": 0.85,
            "style": 0.1,
            "use_speaker_boost": True
        }
    }
}

# Voice configurations for different personas using Google Cloud TTS
PERSONA_VOICES = {
    "skeptical": {
        "language_code": "en-US",
        "name": "en-US-Neural2-F",  # Professional, authoritative female voice
        "ssml_gender": texttospeech.SsmlVoiceGender.FEMALE,
        "speaking_rate": 0.95,  # Slightly slower
        "pitch": -2.0,  # Slightly lower pitch
        "volume_gain_db": 0.0
    },
    "technical": {
        "language_code": "en-US", 
        "name": "en-US-Neural2-D",  # Enthusiastic male voice
        "ssml_gender": texttospeech.SsmlVoiceGender.MALE,
        "speaking_rate": 1.1,  # Slightly faster
        "pitch": 1.0,  # Higher pitch for enthusiasm
        "volume_gain_db": 0.0
    },
    "friendly": {
        "language_code": "en-US",
        "name": "en-US-Neural2-C",  # Warm, friendly female voice  
        "ssml_gender": texttospeech.SsmlVoiceGender.FEMALE,
        "speaking_rate": 1.0,  # Normal speed
        "pitch": 2.0,  # Warm tone
        "volume_gain_db": 0.0
    }
}

# Fallback voice settings
FALLBACK_VOICE = {
    "language_code": "en-US",
    "name": "en-US-Studio-O",
    "ssml_gender": texttospeech.SsmlVoiceGender.FEMALE,
    "speaking_rate": 1.0,
    "pitch": 0.0,
    "volume_gain_db": 0.0
}

class ElevenLabsTTS:
    """ElevenLabs TTS service for persona-specific voices"""
    
    def __init__(self):
        self.api_key = os.getenv('ELEVENLABS_API_KEY')
        self.base_url = "https://api.elevenlabs.io/v1"
        self.available = self.api_key is not None
        
        if not self.available:
            logger.warning("ElevenLabs API key not found. ElevenLabs TTS will not be available.")
        else:
            logger.info("ElevenLabs TTS initialized successfully")
    
    def synthesize_speech(self, text: str, persona: str = "friendly") -> Optional[bytes]:
        """Synthesize speech using ElevenLabs API"""
        if not self.available:
            logger.error("ElevenLabs TTS not available - API key missing")
            return None
        
        try:
            # Get voice configuration for persona
            voice_config = ELEVENLABS_PERSONA_VOICES.get(persona, ELEVENLABS_PERSONA_VOICES["friendly"])
            
            # Prepare the request
            url = f"{self.base_url}/text-to-speech/{voice_config['voice_id']}"
            
            headers = {
                "Accept": "audio/mpeg",
                "Content-Type": "application/json",
                "xi-api-key": self.api_key
            }
            
            data = {
                "text": text,
                "model_id": voice_config["model_id"],
                "voice_settings": voice_config["voice_settings"]
            }
            
            logger.info(f"Synthesizing speech with ElevenLabs for persona '{persona}' (text length: {len(text)} chars)")
            
            # Make the request
            response = requests.post(url, json=data, headers=headers, timeout=30)
            
            if response.status_code == 200:
                audio_data = response.content
                logger.info(f"ElevenLabs TTS synthesis successful - generated {len(audio_data)} bytes")
                return audio_data
            else:
                logger.error(f"ElevenLabs API error: {response.status_code} - {response.text}")
                return None
                
        except requests.exceptions.Timeout:
            logger.error("ElevenLabs API request timed out")
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"ElevenLabs API request failed: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error in ElevenLabs TTS: {str(e)}")
            return None
    
    def get_available_voices(self) -> Optional[Dict]:
        """Get available voices from ElevenLabs"""
        if not self.available:
            return None
        
        try:
            url = f"{self.base_url}/voices"
            headers = {"xi-api-key": self.api_key}
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Failed to get ElevenLabs voices: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error getting ElevenLabs voices: {str(e)}")
            return None

class EnhancedTextToSpeech:
    """Enhanced TTS service with persona-specific voices using ElevenLabs (primary) and Google Cloud TTS (backup)"""
    
    def __init__(self):
        self.google_client = None
        self.elevenlabs_client = ElevenLabsTTS()
        self._initialize_google_client()
        
    def _initialize_google_client(self):
        """Initialize Google Cloud TTS client as backup"""
        try:
            # Get credentials from environment variables
            credentials_info = {
                'type': os.getenv('TYPE'),
                'project_id': os.getenv('PROJECT_ID'),
                'private_key_id': os.getenv('PRIVATE_KEY_ID'),
                'private_key': os.getenv('PRIVATE_KEY').replace('\\n', '\n') if os.getenv('PRIVATE_KEY') else None,
                'client_email': os.getenv('CLIENT_EMAIL'),
                'client_id': os.getenv('CLIENT_ID'),
                'auth_uri': os.getenv('AUTH_URI'),
                'token_uri': os.getenv('TOKEN_URI'),
                'auth_provider_x509_cert_url': os.getenv('AUTH_PROVIDER_X509_CERT_URL'),
                'client_x509_cert_url': os.getenv('CLIENT_X509_CERT_URL'),
                'universe_domain': os.getenv('UNIVERSE_DOMAIN', 'googleapis.com')
            }
            
            # Check if all required credentials are present
            if not all([credentials_info['type'], credentials_info['project_id'], 
                       credentials_info['private_key'], credentials_info['client_email']]):
                logger.error("Missing required Google Cloud credentials")
                return
            
            # Create credentials object
            credentials = service_account.Credentials.from_service_account_info(
                credentials_info,
                scopes=['https://www.googleapis.com/auth/cloud-platform']
            )
            
            # Initialize the client with credentials and timeout settings
            from google.api_core import client_options
            client_opts = client_options.ClientOptions()
            
            self.google_client = texttospeech.TextToSpeechClient(
                credentials=credentials,
                client_options=client_opts
            )
            logger.info("Google Cloud TTS client initialized successfully as backup")
            
        except Exception as e:
            logger.error(f"Error initializing Google Cloud TTS client: {str(e)}")
            self.google_client = None
    
    def convert_text_to_speech_with_persona(self, text: str, persona: str = "friendly", output_path: str = None) -> Optional[bytes]:
        """Convert text to speech with persona-specific voice using ElevenLabs (primary) or Google Cloud TTS (backup)"""
        
        # Try ElevenLabs first
        if self.elevenlabs_client.available:
            logger.info(f"Attempting TTS with ElevenLabs for persona '{persona}'")
            audio_data = self.elevenlabs_client.synthesize_speech(text, persona)
            
            if audio_data:
                logger.info("ElevenLabs TTS successful")
                # Save to file if output_path is provided
                if output_path:
                    self._save_audio_file(audio_data, output_path)
                return audio_data
            else:
                logger.warning("ElevenLabs TTS failed, falling back to Google Cloud TTS")
        else:
            logger.info("ElevenLabs not available, using Google Cloud TTS")
        
        # Fallback to Google Cloud TTS
        if not self.google_client:
            logger.error("Both ElevenLabs and Google Cloud TTS are unavailable")
            return None
        
        # Retry logic for Google Cloud TTS - try up to 3 times
        max_retries = 3
        for attempt in range(max_retries):
            try:
                if attempt > 0:
                    logger.info(f"Retrying Google Cloud TTS (attempt {attempt + 1}/{max_retries})")
                    
                return self._synthesize_speech_google_internal(text, persona, output_path)
                
            except Exception as e:
                logger.error(f"Google Cloud TTS attempt {attempt + 1} failed: {str(e)}")
                if attempt == max_retries - 1:
                    # Last attempt failed
                    import traceback
                    logger.error(f"All Google Cloud TTS attempts failed. Full traceback: {traceback.format_exc()}")
                    return None
                else:
                    # Wait a bit before retrying
                    import time
                    time.sleep(0.5)
        
        return None
    
    def _save_audio_file(self, audio_data: bytes, output_path: str):
        """Save audio data to file"""
        try:
            # Create directory only if output_path contains a directory
            output_dir = os.path.dirname(output_path)
            if output_dir:  # Only create directory if it's not empty
                os.makedirs(output_dir, exist_ok=True)
            
            with open(output_path, 'wb') as out:
                out.write(audio_data)
            logger.info(f"Saved audio to: {output_path}")
        except Exception as e:
            logger.error(f"Error saving audio file: {str(e)}")
    
    def _synthesize_speech_google_internal(self, text: str, persona: str, output_path: str = None) -> Optional[bytes]:
        """Internal method to perform Google Cloud TTS synthesis"""
        try:
            logger.info(f"Converting text to speech with {persona} persona (text length: {len(text)} chars)")
            
            # Get voice settings for persona
            voice_config = PERSONA_VOICES.get(persona, FALLBACK_VOICE)
            
            # Set the text input to be synthesized
            synthesis_input = texttospeech.SynthesisInput(text=text)

            # Build the voice request with persona-specific settings
            voice = texttospeech.VoiceSelectionParams(
                language_code=voice_config["language_code"],
                name=voice_config["name"],
                ssml_gender=voice_config["ssml_gender"]
            )

            # Select the type of audio file with persona-specific audio settings
            audio_config = texttospeech.AudioConfig(
                audio_encoding=texttospeech.AudioEncoding.MP3,
                speaking_rate=voice_config["speaking_rate"],
                pitch=voice_config["pitch"],
                volume_gain_db=voice_config["volume_gain_db"]
            )

            # Perform the text-to-speech request with timeout
            import time
            start_time = time.time()
            logger.info(f"Starting Google Cloud TTS synthesis for {len(text)} characters...")
            
            # Add timeout to the request (15 seconds max to ensure it completes)
            response = self.google_client.synthesize_speech(
                input=synthesis_input,
                voice=voice,
                audio_config=audio_config,
                timeout=15.0  # 15 second timeout - generous to ensure completion
            )
            
            synthesis_time = time.time() - start_time
            logger.info(f"Google Cloud TTS synthesis completed in {synthesis_time:.2f} seconds")
            
            # The response's audio_content is binary
            audio_data = response.audio_content
            
            # Save to file if output_path is provided
            if output_path:
                self._save_audio_file(audio_data, output_path)
            
            logger.info(f"Generated {len(audio_data)} bytes of audio with {voice_config['name']} voice")
            return audio_data
            
        except Exception as e:
            import traceback
            logger.error(f"Error in TTS synthesis: {str(e)}")
            logger.error(f"Full traceback: {traceback.format_exc()}")
            
            # Check if it's a timeout error
            if "timeout" in str(e).lower() or "deadline" in str(e).lower():
                logger.error("Google Cloud TTS request timed out")
            
            raise e  # Re-raise to be caught by retry logic
    
    def get_available_voices(self) -> Dict:
        """Get list of available voices for each persona from both ElevenLabs and Google Cloud"""
        result = {
            "elevenlabs": {
                "available": self.elevenlabs_client.available,
                "persona_voices": {},
                "all_voices": None
            },
            "google_cloud": {
                "available": self.google_client is not None,
                "persona_voices": {},
                "all_voices": None
            }
        }
        
        # Get ElevenLabs voices
        if self.elevenlabs_client.available:
            try:
                result["elevenlabs"]["persona_voices"] = {
                    persona: {
                        "voice_id": config["voice_id"],
                        "model_id": config["model_id"],
                        "voice_settings": config["voice_settings"]
                    }
                    for persona, config in ELEVENLABS_PERSONA_VOICES.items()
                }
                
                # Get all available ElevenLabs voices
                all_voices = self.elevenlabs_client.get_available_voices()
                if all_voices:
                    result["elevenlabs"]["all_voices"] = all_voices
                    
            except Exception as e:
                logger.error(f"Error getting ElevenLabs voices: {str(e)}")
                result["elevenlabs"]["error"] = str(e)
        
        # Get Google Cloud voices
        if self.google_client:
            try:
                # List available voices from Google Cloud TTS
                voices = self.google_client.list_voices()
                
                # Filter to English voices
                english_voices = [
                    {
                        "name": voice.name,
                        "language_codes": list(voice.language_codes),
                        "ssml_gender": voice.ssml_gender.name
                    }
                    for voice in voices.voices 
                    if any(lang.startswith('en-') for lang in voice.language_codes)
                ]
                
                result["google_cloud"]["persona_voices"] = {
                    persona: {
                        "name": config["name"],
                        "language_code": config["language_code"],
                        "gender": config["ssml_gender"].name,
                        "speaking_rate": config["speaking_rate"],
                        "pitch": config["pitch"]
                    }
                    for persona, config in PERSONA_VOICES.items()
                }
                
                result["google_cloud"]["all_voices"] = {
                    "available_voices": len(english_voices),
                    "sample_voices": english_voices[:15]  # First 15 for reference
                }
                
            except Exception as e:
                logger.error(f"Error getting Google Cloud voices: {str(e)}")
                result["google_cloud"]["error"] = str(e)
        
        return result
    
    def test_persona_voice(self, persona: str, test_text: str = "Hello! This is a test of the text to speech system.") -> Optional[bytes]:
        """Test a specific persona voice with sample text"""
        return self.convert_text_to_speech_with_persona(test_text, persona)
    
    def test_elevenlabs_only(self, persona: str, test_text: str = "Hello! This is a test of ElevenLabs TTS.") -> Optional[bytes]:
        """Test ElevenLabs TTS specifically"""
        if self.elevenlabs_client.available:
            return self.elevenlabs_client.synthesize_speech(test_text, persona)
        return None
    
    def test_google_cloud_only(self, persona: str, test_text: str = "Hello! This is a test of Google Cloud TTS.") -> Optional[bytes]:
        """Test Google Cloud TTS specifically"""
        if self.google_client:
            try:
                return self._synthesize_speech_google_internal(test_text, persona)
            except Exception as e:
                logger.error(f"Google Cloud TTS test failed: {str(e)}")
                return None
        return None

# Global TTS instance
tts_service = EnhancedTextToSpeech()

# Convenience functions for external use
def convert_text_to_speech_with_persona(text: str, persona: str = "friendly", output_path: str = None) -> Optional[bytes]:
    """Convert text to speech with persona-specific voice"""
    return tts_service.convert_text_to_speech_with_persona(text, persona, output_path)

def get_persona_voice_info(persona: str) -> Dict:
    """Get voice information for a specific persona"""
    voice_config = PERSONA_VOICES.get(persona, FALLBACK_VOICE)
    return {
        "name": voice_config["name"],
        "language_code": voice_config["language_code"],
        "gender": voice_config["ssml_gender"].name,
        "speaking_rate": voice_config["speaking_rate"],
        "pitch": voice_config["pitch"],
        "volume_gain_db": voice_config["volume_gain_db"]
    }

def list_available_voices() -> Dict:
    """List all available voices"""
    return tts_service.get_available_voices()

def test_all_personas(test_text: str = "Hello! I'm excited to hear about your business idea.") -> Dict[str, Dict[str, bool]]:
    """Test all persona voices with both ElevenLabs and Google Cloud TTS"""
    results = {
        "elevenlabs": {},
        "google_cloud": {},
        "combined": {}
    }
    
    for persona in ELEVENLABS_PERSONA_VOICES.keys():
        # Test ElevenLabs
        elevenlabs_audio = tts_service.test_elevenlabs_only(persona, test_text)
        results["elevenlabs"][persona] = elevenlabs_audio is not None and len(elevenlabs_audio) > 0
        
        # Test Google Cloud
        google_audio = tts_service.test_google_cloud_only(persona, test_text)
        results["google_cloud"][persona] = google_audio is not None and len(google_audio) > 0
        
        # Test combined (primary + backup)
        combined_audio = tts_service.test_persona_voice(persona, test_text)
        results["combined"][persona] = combined_audio is not None and len(combined_audio) > 0
        
        logger.info(f"Persona '{persona}' test results:")
        logger.info(f"  ElevenLabs: {'SUCCESS' if results['elevenlabs'][persona] else 'FAILED'}")
        logger.info(f"  Google Cloud: {'SUCCESS' if results['google_cloud'][persona] else 'FAILED'}")
        logger.info(f"  Combined: {'SUCCESS' if results['combined'][persona] else 'FAILED'}")
    
    return results

def get_tts_status() -> Dict:
    """Get status of both TTS services"""
    return {
        "elevenlabs": {
            "available": tts_service.elevenlabs_client.available,
            "api_key_configured": os.getenv('ELEVENLABS_API_KEY') is not None
        },
        "google_cloud": {
            "available": tts_service.google_client is not None,
            "credentials_configured": all([
                os.getenv('PROJECT_ID'),
                os.getenv('PRIVATE_KEY'),
                os.getenv('CLIENT_EMAIL')
            ])
        }
    }