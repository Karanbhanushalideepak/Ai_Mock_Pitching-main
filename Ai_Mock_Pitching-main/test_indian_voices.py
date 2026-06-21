#!/usr/bin/env python3
"""
Test script to verify Indian English voices work correctly
"""
import os
import sys
from dotenv import load_dotenv

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

# Load environment variables
load_dotenv()

from app.services.enhanced_text_to_speech import EnhancedTextToSpeech

def test_indian_voices():
    """Test all three personas with Indian English voices"""
    
    # Initialize TTS service
    tts = EnhancedTextToSpeech()
    
    # Test messages for each persona
    test_messages = {
        "skeptical": "I have some concerns about your business model. Can you explain how you plan to achieve profitability?",
        "technical": "That's an interesting technical approach! Can you walk me through the architecture and scalability considerations?",
        "friendly": "Welcome to our pitch session! I'm excited to hear about your innovative solution. Please tell me more about your vision."
    }
    
    print("Testing Indian English voices for all personas...")
    print("=" * 60)
    
    for persona, message in test_messages.items():
        print(f"\nTesting {persona.upper()} persona...")
        print(f"Message: {message}")
        
        try:
            # Generate audio
            audio_data = tts.convert_text_to_speech_with_persona(
                text=message,
                persona=persona,
                output_path=f"test_audio_{persona}_indian.mp3"
            )
            
            if audio_data:
                print(f"✅ SUCCESS: Generated {len(audio_data)} bytes of audio")
                print(f"   Saved to: test_audio_{persona}_indian.mp3")
            else:
                print(f"❌ FAILED: Could not generate audio for {persona} persona")
                
        except Exception as e:
            print(f"❌ ERROR: {str(e)}")
    
    print("\n" + "=" * 60)
    print("Test completed! Check the generated MP3 files to verify voice quality.")
    print("If any persona failed, check the voice IDs in enhanced_text_to_speech.py")

if __name__ == "__main__":
    test_indian_voices()