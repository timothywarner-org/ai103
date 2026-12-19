"""
AI-103 Episode 18: Azure AI Speech SDK Pipeline
Demonstrates SpeechSynthesizer with SSML and SpeechRecognizer transcription.
"""

import os
import sys
from dotenv import load_dotenv
import azure.cognitiveservices.speech as speechsdk

load_dotenv()

def main() -> None:
    speech_key = os.getenv("AZURE_SPEECH_KEY")
    speech_region = os.getenv("AZURE_SPEECH_REGION", "eastus2")

    if not speech_key:
        print("[ERROR] AZURE_SPEECH_KEY is not set in .env")
        sys.exit(1)

    print("=" * 65)
    print("  AI-103 Episode 18: Dedicated Azure AI Speech SDK Pipeline")
    print("=" * 65)

    speech_config = speechsdk.SpeechConfig(subscription=speech_key, region=speech_region)
    speech_config.speech_synthesis_voice_name = "en-US-StefanNeural"

    # ========================================================
    # 1. TEXT-TO-SPEECH (TTS) VIA SSML
    # ========================================================
    output_audio_file = "voicemail_greeting.wav"
    audio_output = speechsdk.audio.AudioOutputConfig(filename=output_audio_file)
    synthesizer = speechsdk.SpeechSynthesizer(speech_config=speech_config, audio_config=audio_output)

    ssml_markup = """
    <speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis"
           xmlns:mstts="https://www.w3.org/2001/mstts" xml:lang="en-US">
      <voice name="en-US-JennyNeural">
        <mstts:express-as style="cheerful">
          Welcome to Contoso Travel Advisory!
        </mstts:express-as>
        <break time="500ms"/>
        Your itinerary code is <say-as interpret-as="digits">98210</say-as>.
        <prosody rate="+10%" pitch="-1st">
          Have a wonderful and safe journey.
        </prosody>
      </voice>
    </speak>
    """

    print(f"\n[1/2] Synthesizing audio via SSML to '{output_audio_file}'...")
    synth_res = synthesizer.speak_ssml(ssml_markup)

    if synth_res.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
        print("✓ Audio synthesis completed successfully.")
    elif synth_res.reason == speechsdk.ResultReason.Canceled:
        print(f"✗ Synthesis canceled: {synth_res.cancellation_details.error_details}")

    # ========================================================
    # 2. SPEECH-TO-TEXT (STT) TRANSCRIPTION
    # ========================================================
    print(f"\n[2/2] Transcribing '{output_audio_file}' via SpeechRecognizer...")
    audio_input = speechsdk.audio.AudioConfig(filename=output_audio_file)
    recognizer = speechsdk.SpeechRecognizer(speech_config=speech_config, audio_config=audio_input)

    rec_res = recognizer.recognize_once()

    if rec_res.reason == speechsdk.ResultReason.RecognizedSpeech:
        print(f"✓ Transcribed Output:\n  \"{rec_res.text}\"")
        print(f"  Duration Ticks: {rec_res.duration}")
    elif rec_res.reason == speechsdk.ResultReason.NoMatch:
        print("✗ No speech recognized in audio stream.")
    elif rec_res.reason == speechsdk.ResultReason.Canceled:
        print(f"✗ Recognition canceled: {rec_res.cancellation_details.error_details}")

if __name__ == "__main__":
    main()
