# Episode 17: Develop a Speech-Capable Generative AI Application

## Overview
This module demonstrates acoustic multimodal inference using Azure OpenAI models:
1. **Expressive Text-to-Speech (`gpt-4o-mini-tts`)**: Streams synthesized binary audio with customizable prosodic instructions (e.g., tone, emotion, and pace).
2. **Audio Transcription (`gpt-4o-mini-transcribe`)**: Converts binary audio waveforms into normalized, punctuated linguistic transcripts.

---

## Setup & Configuration

1. Navigate to this directory:
   ```bash
   cd /Users/sev1pi/Downloads/transcripts/AI-103/code/Episode-17-Speech-Capable-GenAI-App
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure `.env`:
   ```bash
   cp .env.example .env
   ```
   Set your target Azure OpenAI endpoint and model deployments:
   ```ini
   AZURE_OPENAI_ENDPOINT=https://<your-resource-name>.openai.azure.com/openai/v1
   AZURE_TTS_MODEL=gpt-4o-mini-tts
   AZURE_STT_MODEL=gpt-4o-mini-transcribe
   ```

---

## Running the Speech GenAI App

Execute the script:
```bash
python speech_genai_app.py
```

### Script Execution Workflow
- Synthesizes speech to `output/greeting.mp3` using voice persona `alloy` with an authoritative tone.
- Ingests an audio file and transcribes it back to text via `gpt-4o-mini-transcribe`.
