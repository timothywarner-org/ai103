# AI-103 Episode 20: Develop an Azure Speech Voice Live Agent in Microsoft Foundry

> **Measurable Learning Objective:** By the end of this guide, you will be able to contrast half-duplex turn-based audio with full-duplex conversational streaming, configure Voice Live mode in Microsoft Foundry, select between PCM16 and G.711 audio codecs, establish bidirectional WebSocket sessions using the `azure-ai-voicelive` SDK, and implement barge-in interruption handling via the `input_audio_buffer.speech_started` event.

---

## 1. Architectural Paradigm: Push-to-Talk vs. Full-Duplex Voice Live

```
+---------------------------------------------------------------------------------+
|                       PUSH-TO-TALK VS. REAL-TIME VOICE LIVE                     |
+---------------------------------------------------------------------------------+
|  DIMENSION          | HALF-DUPLEX (PUSH-TO-TALK)    | FULL-DUPLEX (VOICE LIVE)  |
+---------------------+-------------------------------+---------------------------+
|  Connection Type    | Discrete HTTP Request/Response| Persistent Bidirectional  |
|                     | cycles (Poll / Upload)        | WebSocket connection      |
+---------------------+-------------------------------+---------------------------+
|  Conversational Flow| Rigid turn boundaries;        | Natural flowing dialogue; |
|                     | must wait for audio to finish | simultaneous listen/speak |
+---------------------+-------------------------------+---------------------------+
|  Interruption       | Impossible; agent speaks      | Native Barge-in; user can |
|  (Barge-in)         | until audio buffer completes  | cut in and redirect model |
+---------------------+-------------------------------+---------------------------+
|  Acoustic Latency   | High (Batch transcribe ->     | Sub-second latency;       |
|                     | LLM -> Batch synthesize)      | incremental audio chunks  |
+---------------------------------------------------------------------------------+
```

```
                          VOICE LIVE WEBSOCKET STREAMING
                                         |
[ USER SPEECH VIA MIC ] <=================================> [ AGENT PLAYBACK VIA SPEAKER ]
           |                                                            ^
           v                                                            |
+-----------------------------------------------------------------------+
|  PERSISTENT BIDIRECTIONAL WEBSOCKET (Client <--> Voice Live Gateway)  |
|  - Streams inbound PCM16/G.711 audio frames                           |
|  - Streams outbound neural audio chunks + text deltas                 |
|  - Client monitors `input_audio_buffer.speech_started` (Barge-In)    |
+-----------------------------------------------------------------------+
                                   |
                                   v
+-----------------------------------------------------------------------+
|  SERVER-SIDE FOUNDRY AGENT                                            |
|  - Server Voice Activity Detection (Server VAD)                       |
|  - Dynamic Turn Detection & Context-Aware Prompt Synthesis            |
+-----------------------------------------------------------------------+
```

---

## 2. Audio Codecs & Acoustic Processing Layer

Voice Live supports two enterprise audio transmission codecs:

```
+---------------------------------------------------------------------------------+
|                         VOICE LIVE AUDIO CODEC SELECTION                        |
+---------------------------------------------------------------------------------+
|  CODEC              | SPECIFICATION                 | OPTIMAL DEPLOYMENT        |
+---------------------+-------------------------------+---------------------------+
|  PCM16              | 16-bit uncompressed linear PCM| Native web apps, high-    |
|                     | (Full acoustic fidelity)      | bandwidth desktop clients |
+---------------------+-------------------------------+---------------------------+
|  G.711              | 64 kbps logarithmic companding| Telephony (VoIP / SIP /   |
|  (mu-law / a-law)   | speech codec                  | PSTN), mobile constraints |
+---------------------------------------------------------------------------------+
```

* **Integrated Digital Signal Processing (DSP):**
  * **Acoustic Echo Cancellation (AEC):** Prevents speaker output from looping back into the microphone.
  * **Noise Reduction:** Filters non-vocal background frequencies (typing, HVAC hum).
  * **Turn Detection:** Uses Server Voice Activity Detection (VAD) to evaluate pauses and determine when the human speaker has yielded the conversational floor.

---

## 3. Portal Walkthrough: Enabling Voice Mode

1. **Open Agent Canvas:** In `ai.azure.com`, navigate to **Build > Agents** and open target agent.
2. **Toggle Voice Mode:** Switch the **Voice Mode** toggle to **Active**.
3. **Configure Voice Persona:**
   * Filter voice catalog by Gender, Age, and Capability (**Context-Aware Neural Voices**).
   * Select candidate neural voice (e.g., `en-US-AndrewMultilingualNeural`).
4. **Tune Conversational Timing:**
   * **Interim Response:** Enable low-latency vocal placeholders (*"Let me look into that for you..."*) while long-running tool queries execute.
   * **Proactive Engagement:** Configure automatic conversational probes when user silences exceed thresholds (*"Are you still with me?"*).
5. **Interactive Test:** Click microphone icon, converse freely, and deliberately test **interruption** by speaking over the agent mid-sentence.

---

## 4. Implementation Walkthrough: Client Application with `azure-ai-voicelive`

```python
import asyncio
import os
from azure.identity import AzureCliCredential
from azure.ai.voicelive import VoiceLiveClient
from azure.ai.voicelive.models import (
    RequestSession,
    ServerVadTurnDetection,
    AudioFormat
)

async def main():
    endpoint = os.environ["AZURE_AI_PROJECT_ENDPOINT"]
    agent_name = os.environ["AZURE_AI_AGENT_NAME"]
    project_name = os.environ["AZURE_AI_PROJECT_NAME"]
    credential = AzureCliCredential()

    # 1. Establish Bidirectional WebSocket Connection
    async with VoiceLiveClient(endpoint=endpoint, credential=credential) as client:
        # 2. Configure Full-Duplex Session Parameters
        session_config = RequestSession(
            modalities=["text", "audio"],
            voice="en-US-AndrewMultilingualNeural",
            input_audio_format=AudioFormat.PCM16,
            output_audio_format=AudioFormat.PCM16,
            turn_detection=ServerVadTurnDetection(
                threshold=0.5,
                prefix_padding_ms=300,
                silence_duration_ms=500
            ),
            input_audio_echo_cancellation=True,
            input_audio_noise_reduction=True
        )

        session = await client.connect_agent(
            agent_name=agent_name,
            project_name=project_name,
            session=session_config
        )

        print("[Connected to Voice Live Session. Speak into microphone...]")

        # 3. Asynchronous Event Dispatch Loop
        async for event in session:
            # Handle Barge-In Interruption
            if event.type == "input_audio_buffer.speech_started":
                print("\n[Barge-In Detected]: User spoke mid-turn. Halting speaker playback immediately.")
                # Flush local speaker buffer here

            # Handle Inbound Streaming Audio Delta
            elif event.type == "response.audio.delta":
                # Ingest raw PCM16 audio bytes and route to local speaker stream
                pass

            # Handle Inbound Transcribed Text Token
            elif event.type == "response.audio_transcript.delta":
                print(event.delta, end="", flush=True)

            elif event.type == "session.finished":
                break

if __name__ == "__main__":
    asyncio.run(main())
```

---

## 5. Summary & Verification Checklist

### 5.1 Key Takeaways

* **Full-Duplex Streaming:** Voice Live replaces discrete half-duplex HTTP polling with persistent, bidirectional WebSockets.
* **Barge-in Interruption:** Modern voice agents support natural human conversation by listening and speaking simultaneously, halting output when `input_audio_buffer.speech_started` fires.
* **Telephony Optimization:** Use G.711 compression for bandwidth-constrained PSTN/VoIP connections and PCM16 for high-fidelity native web experiences.
* **Server-Side Agent Binding:** Voice Live attaches directly to Foundry agent definitions, inheriting prompt instructions, tool bindings, and vector knowledge bases.

### 5.2 Practical Verification Checklist

| Status | Verification Step | Expected Outcome |
| :---: | :--- | :--- |
| [ ] | Activate Voice Mode Toggle | Voice mode enabled on target agent in Foundry portal canvas. |
| [ ] | Select Context-Aware Voice | Deployed voice tested and verified (e.g., AndrewMultilingualNeural). |
| [ ] | WebSocket Connection | Client logs successful connection establishment over `azure-ai-voicelive`. |
| [ ] | Full-Duplex Audio Stream | User speaks into microphone; agent responds via speaker with minimal latency. |
| [ ] | Validate Interruption | Speaking during agent playback immediately triggers `speech_started` and halts output. |
| [ ] | Codec Compatibility | Audio pipeline verified against target format (PCM16 or G.711). |
