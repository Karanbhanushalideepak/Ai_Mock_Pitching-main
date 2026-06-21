#!/usr/bin/env python3
"""
Script to fetch ElevenLabs voices and find Indian-style English voices
"""
import os
import requests
import json
from typing import List, Dict
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def get_elevenlabs_voices() -> List[Dict]:
    """Fetch all available voices from ElevenLabs API"""
    api_key = os.getenv('ELEVENLABS_API_KEY')
    if not api_key:
        print("Error: ELEVENLABS_API_KEY not found in environment variables")
        return []
    
    try:
        url = "https://api.elevenlabs.io/v1/voices"
        headers = {"xi-api-key": api_key}
        
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            return data.get('voices', [])
        else:
            print(f"Error fetching voices: {response.status_code} - {response.text}")
            return []
            
    except Exception as e:
        print(f"Error: {str(e)}")
        return []

def filter_indian_voices(voices: List[Dict]) -> List[Dict]:
    """Filter voices that might be Indian or have Indian accent"""
    indian_keywords = [
        'indian', 'india', 'hindi', 'bengali', 'tamil', 'telugu', 'marathi',
        'gujarati', 'punjabi', 'kannada', 'malayalam', 'urdu', 'accent',
        'arjun', 'priya', 'ravi', 'ananya', 'raj', 'deepika', 'vikram',
        'shreya', 'amit', 'kavya', 'rohan', 'meera', 'aditya', 'pooja'
    ]
    
    indian_voices = []
    
    for voice in voices:
        voice_name = voice.get('name', '').lower()
        voice_description = voice.get('description', '').lower()
        voice_labels = voice.get('labels', {})
        
        # Check name, description, and labels for Indian keywords
        text_to_check = f"{voice_name} {voice_description}"
        if voice_labels:
            text_to_check += " " + " ".join(str(v).lower() for v in voice_labels.values())
        
        if any(keyword in text_to_check for keyword in indian_keywords):
            indian_voices.append(voice)
    
    return indian_voices

def save_voices_to_file(voices: List[Dict], filename: str):
    """Save voices to a text file"""
    with open(filename, 'w', encoding='utf-8') as f:
        f.write("ElevenLabs Indian-Style English Voices\n")
        f.write("=" * 50 + "\n\n")
        
        if not voices:
            f.write("No Indian-style voices found.\n")
            return
        
        for i, voice in enumerate(voices, 1):
            f.write(f"{i}. {voice.get('name', 'Unknown')}\n")
            f.write(f"   Voice ID: {voice.get('voice_id', 'N/A')}\n")
            f.write(f"   Description: {voice.get('description', 'No description')}\n")
            f.write(f"   Category: {voice.get('category', 'N/A')}\n")
            
            labels = voice.get('labels', {})
            if labels:
                f.write(f"   Labels: {labels}\n")
            
            # Check if it's suitable for different personas
            voice_name_lower = voice.get('name', '').lower()
            description_lower = voice.get('description', '').lower()
            
            suitable_for = []
            if any(word in voice_name_lower + description_lower for word in ['professional', 'authoritative', 'serious', 'business']):
                suitable_for.append('skeptical')
            if any(word in voice_name_lower + description_lower for word in ['enthusiastic', 'energetic', 'excited', 'technical']):
                suitable_for.append('technical')
            if any(word in voice_name_lower + description_lower for word in ['warm', 'friendly', 'kind', 'gentle']):
                suitable_for.append('friendly')
            
            if suitable_for:
                f.write(f"   Suitable for personas: {', '.join(suitable_for)}\n")
            
            f.write("\n")

def main():
    print("Fetching ElevenLabs voices...")
    all_voices = get_elevenlabs_voices()
    
    if not all_voices:
        print("Failed to fetch voices. Please check your API key and internet connection.")
        return
    
    print(f"Found {len(all_voices)} total voices")
    
    # Filter for Indian voices
    indian_voices = filter_indian_voices(all_voices)
    print(f"Found {len(indian_voices)} potential Indian-style voices")
    
    # Save to file
    filename = "indian_voices_list.txt"
    save_voices_to_file(indian_voices, filename)
    print(f"Indian voices saved to {filename}")
    
    # Print some recommendations
    if indian_voices:
        print("\nTop recommendations for different personas:")
        for voice in indian_voices[:3]:  # Show first 3
            print(f"- {voice.get('name')}: {voice.get('voice_id')} - {voice.get('description', 'No description')}")

if __name__ == "__main__":
    main()