"""
AI-103 Episode 17: Speech-Capable Generative AI App
Demonstrates Text-to-Speech synthesis and Speech-to-Text transcription via OpenAI API.
"""

import os
import sys
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

load_dotenv()

def main() -> None:
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    tts_model = os.getenv("AZURE_TTS_MODEL", "gpt-4o-mini-tts")
    stt_model = os.getenv("AZURE_STT_MODEL", "gpt-4o-mini-transcribe")

    if not endpoint:
        print("[ERROR] AZURE_OPENAI_ENDPOINT is not set in .env")
        sys.exit(1)

    print("=" * 65)
    print("  AI-103 Episode 17: Multimodal Audio Ingress & Egress")
    print("=" * 65)

    token_provider = get_bearer_token_provider(
        DefaultAzureCredential(), "https://cognitiveservices.azure.com/.default"
    )
    client = OpenAI(base_url=endpoint, azure_ad_token_provider=token_provider)

    # 1. Text-to-Speech (TTS)
    print(f"\n[1/2] Synthesizing Expressive Speech using '{tts_model}'...")
    os.makedirs("output", exist_ok=True)
    speech_output_path = os.path.join("output", "greeting.mp3")

    synth_text = "Security verification complete. Welcome to Contoso Enterprise Headquarters."
    try:
        with client.audio.speech.with_streaming_response.create(
            model=tts_model,
            voice="alloy",
            input=synth_text,
            extra_body={
                "instructions": "Speak in a calm, confident, and professional executive tone."
            }
        ) as response:
            response.stream_to_file(speech_output_path)
        print(f"✓ Binary audio saved successfully: {speech_output_path}")
    except Exception as exc:
        print(f"✗ Speech synthesis failed: {exc}")

    # 2. Speech-to-Text (STT)
    print(f"\n[2/2] Transcribing Binary Audio using '{stt_model}'...")
    if os.path.exists(speech_output_path):
        try:
            with open(speech_output_path, "rb") as audio_file:
                transcript = client.audio.transcriptions.create(
                    model=stt_model,
                    file=audio_file,
                    response_format="text"
                )
            print(f"✓ Extracted Transcription:\n  \"{transcript.strip()}\"\n")
        except Exception as exc:
            print(f"✗ Speech transcription failed: {exc}")
    else:
        print(f"Skipping transcription: File '{speech_output_path}' not found.")

if __name__ == "__main__":
    main()
