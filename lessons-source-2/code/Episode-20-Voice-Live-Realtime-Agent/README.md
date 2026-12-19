# Episode 20: Develop an Azure Speech Voice Live Agent in Microsoft Foundry

## Overview
This module demonstrates building low-latency, full-duplex real-time conversational agents using **Azure Speech Voice Live**:
1. **Bidirectional WebSocket Streaming**: Replaces half-duplex turn-based HTTP polling with persistent full-duplex audio I/O.
2. **Barge-in Interruption**: Handles the `input_audio_buffer.speech_started` event to immediately halt speaker playback when the user interrupts mid-sentence.
3. **Telephony Codec Selection**: Configures PCM16 for desktop web and G.711 (mu-law) for bandwidth-constrained telephony integration.

---

## Setup & Configuration

1. Navigate to this directory:
   ```bash
   cd /Users/sev1pi/Downloads/transcripts/AI-103/code/Episode-20-Voice-Live-Realtime-Agent
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure `.env`:
   ```bash
   cp .env.example .env
   ```
   Set your target Foundry Project and Voice Live agent details:
   ```ini
   AZURE_AI_PROJECT_ENDPOINT=https://<your-resource-name>.<region>.api.azureml.ms
   AZURE_AI_PROJECT_NAME=DemoProject
   AZURE_AI_AGENT_NAME=VoiceLiveAgent
   ```

---

## Running the Voice Live Client

Execute the asynchronous client:
```bash
python voice_live_client.py
```

### Event Lifecycle Observed
- Establishes persistent WebSocket session with Server Voice Activity Detection (VAD).
- Streams inbound audio frames and captures real-time text transcription deltas.
- Logs immediate audio flush upon user barge-in (`input_audio_buffer.speech_started`).
