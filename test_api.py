#!/usr/bin/env python3
"""Quick diagnostic to test Gemini Live API connection."""
import os
import asyncio
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
print(f"API Key loaded: {'Yes (' + api_key[:12] + '...)' if api_key else 'MISSING'}")

client = genai.Client(api_key=api_key)

# Correct enum: types.Modality.AUDIO (not types.LiveModality.AUDIO)
candidates = [
    "gemini-2.0-flash-exp",
    "gemini-2.0-flash-live-001",
    "gemini-2.0-flash",
    "gemini-2.5-flash-native-audio-latest",
    "gemini-3.1-flash-live-preview",
]

async def test_model(model_id):
    try:
        config = types.LiveConnectConfig(
            response_modalities=[types.Modality.AUDIO],
        )
        async with client.aio.live.connect(model=model_id, config=config) as session:
            print(f"  ✅ SUCCESS: {model_id}")
            return True
    except Exception as e:
        print(f"  ❌ FAILED {model_id}: {e}")
        return False

async def main():
    print("\n--- Testing Live API models with types.Modality.AUDIO ---")
    for m in candidates:
        result = await test_model(m)
        if result:
            print(f"\n=== USE THIS MODEL: {m} ===")
            return
    print("\n=== No model connected successfully. ===")

asyncio.run(main())
