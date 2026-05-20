#!/usr/bin/env python3
import os
import asyncio
import pyaudio
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load local token variables securely
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("CRITICAL: GEMINI_API_KEY missing from local .env config.")

# Audio Hardware Profile Configurations (Optimized for Gemini Live)
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 16000 # Gemini Live API strictly expects 16kHz audio matrices
CHUNK = 512

async def audio_input_streamer(session, p_audio):
    """Captures hardware microphone array and streams raw PCM bytes to Gemini Live."""
    mic_stream = p_audio.open(
        format=FORMAT, channels=CHANNELS, rate=RATE, input=True, frames_per_buffer=CHUNK
    )
    print("🎙️ Local Audio Capture Thread Bound to Hardware. Speak now...")
    
    try:
        while True:
            # Read raw PCM chunk from microphone
            data = mic_stream.read(CHUNK, exception_on_overflow=False)
            # Route immediate binary stream to Gemini Live session
            await session.send(input={"data": data, "mime_type": f"audio/pcm;rate={RATE}"})
            await asyncio.sleep(0.001) # Yield execution thread cleanly
    except asyncio.CancelledError:
        pass
    finally:
        mic_stream.stop_stream()
        mic_stream.close()

async def audio_output_player(session, p_audio):
    """Listens to the active Gemini Live WebSocket and pushes sound buffers to speakers."""
    speaker_stream = p_audio.open(
        format=FORMAT, channels=CHANNELS, rate=RATE, output=True, frames_per_buffer=CHUNK
    )
    print("🔊 Local Speaker Thread Activated. Listening for agent response...")
    
    try:
        while True:
            async for response in session.receive():
                server_content = response.server_content
                if server_content is not None and server_content.model_turn is not None:
                    for part in server_content.model_turn.parts:
                        # Capture native audio binary payload from Gemini
                        if part.inline_data is not None and part.inline_data.mime_type.startswith("audio/pcm"):
                            raw_audio = part.inline_data.data
                            # Write buffer straight to system sound card
                            speaker_stream.write(raw_audio)
                            
                # Native Truncation: Handle automatic model interrupt if user speaks over it
                if server_content is not None and server_content.interrupted:
                    print("\n⚡ Turn Interrupted! Flushing audio buffers on the fly...")
                    speaker_stream.stop_stream()
                    speaker_stream.start_stream()
            await asyncio.sleep(0.1)
                
    except asyncio.CancelledError:
        pass
    finally:
        speaker_stream.stop_stream()
        speaker_stream.close()

async def run_live_agent():
    """Initializes the Multimodal Live WebSocket handshake pipeline."""
    # Instantiating the official, high-level GenAI Client
    client = genai.Client(api_key=GEMINI_API_KEY)
    
    # Selecting the lightning-fast, multi-modal audio model
    model_id = "gemini-2.5-flash-native-audio-latest"
    
    config = types.LiveConnectConfig(
        response_modalities=[types.Modality.AUDIO], # Forces native audio output (no middle TTS step)
        system_instruction=types.Content(
            parts=[types.Part(text=
                "You are a professional AI voice assistant representing ABT PLUS LLC, "
                "a B2B automation company that builds AI-powered systems for service businesses. "
                "ABT PLUS specializes in automated lead capture, AI qualification, SMS and email nurture sequences, "
                "and calendar booking integrations. Your job is to engage inbound prospects, understand their business needs, "
                "qualify them by asking about their current lead flow and pain points, and book strategy calls. "
                "Be conversational, confident, concise, and solutions-oriented. Never be pushy. "
                "Speak like a knowledgeable systems engineer who genuinely wants to help businesses "
                "stop losing leads to slow follow-up."
            )]
        )
    )
    
    p_audio = pyaudio.PyAudio()
    
    print(f"📡 Handshaking with Google Gemini Live Infrastructure Framework ({model_id})...")
    async with client.aio.live.connect(model=model_id, config=config) as session:
        print("🟢 Connection Established. Voice Pipeline Active.")
        
        # Concurrently drive the independent Input (Mic) and Output (Speaker) loops
        input_task = asyncio.create_task(audio_input_streamer(session, p_audio))
        output_task = asyncio.create_task(audio_output_player(session, p_audio))
        
        await asyncio.gather(input_task, output_task)
        
    p_audio.terminate()

if __name__ == "__main__":
    try:
        asyncio.run(run_live_agent())
    except KeyboardInterrupt:
        print("\n🛑 Voice Agent Execution Safely Halted Locally.")
