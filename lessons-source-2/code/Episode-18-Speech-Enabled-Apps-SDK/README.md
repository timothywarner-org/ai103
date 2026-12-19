# Episode 18: Create Speech-Enabled Apps with Microsoft Foundry

## Overview
This module demonstrates using the purpose-built **Azure AI Speech SDK** (`azure-cognitiveservices-speech`):
1. **Deterministic Speech Synthesis**: Synthesizes audio using neural voices (`en-US-StefanNeural`) with predictable latency and zero token variance.
2. **Speech Synthesis Markup Language (SSML)**: Employs W3C SSML for exact pause timing, phonetic pronunciation, and expressive styles.
3. **Acoustic Transcription**: Ingests recorded WAV audio and returns transcripts with duration metrics and recognition reason diagnostics.

---

## Setup & Configuration

1. Navigate to this directory:
   ```bash
   cd /Users/sev1pi/Downloads/transcripts/AI-103/code/Episode-18-Speech-Enabled-Apps-SDK
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure `.env`:
   ```bash
   cp .env.example .env
   ```
   Set your Speech AI Services endpoint and subscription key:
   ```ini
   AZURE_SPEECH_ENDPOINT=https://<your-resource-name>.services.ai.azure.com/
   AZURE_SPEECH_KEY=your_speech_resource_key_here
   AZURE_SPEECH_REGION=eastus2
   ```

---

## Running the Speech SDK Demo

Execute the script:
```bash
python speech_sdk_demo.py
```

### Script Execution Sequence
1. Synthesizes standard greeting to `voicemail_greeting.wav`.
2. Synthesizes an expressive SSML greeting containing pauses and phonetic pronunciation.
3. Transcribes the generated WAV file and validates duration ticks and recognition metadata.
