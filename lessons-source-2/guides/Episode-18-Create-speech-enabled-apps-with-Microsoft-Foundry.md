# AI-103 Episode 18: Create Speech-Enabled Apps with Microsoft Foundry

> **Measurable Learning Objective:** By the end of this guide, you will be able to contrast the purpose-built Azure Speech SDK with generative multimodal audio models, configure `SpeechConfig` and `AudioConfig` pipelines, transcribe recorded audio via `SpeechRecognizer.recognize_once()`, synthesize neural speech via `SpeechSynthesizer`, and formulate Speech Synthesis Markup Language (SSML) for fine-grained prosodic control.

---

## 1. Dedicated Speech Services vs. Multimodal Generative LLMs

In Episode 17, we explored generative multimodal models (`gpt-4o-mini-tts`). In Episode 18, we contrast this with the purpose-built **Azure AI Speech Service**:

```
+---------------------------------------------------------------------------------+
|                       AZURE SPEECH SERVICE VS. GENERATIVE LLMS                  |
+---------------------------------------------------------------------------------+
|  DIMENSION          | AZURE AI SPEECH SDK           | GENERATIVE MULTIMODAL LLMS|
+---------------------+-------------------------------+---------------------------+
|  Economic Model     | Billed per audio hour/second  | Billed per audio token    |
|                     | (Predictable batch economics) | (Variable token depletion)|
+---------------------+-------------------------------+---------------------------+
|  Acoustic           | 100% identical pronunciation  | Subtle stochastic acoustic|
|  Repeatability      | across repeated invocations   | variance between runs     |
+---------------------+-------------------------------+---------------------------+
|  Prosodic Control   | W3C SSML XML markup           | Probabilistic natural     |
|                     | (Exact pauses, pitch, phoneme)| language instruction hints|
+---------------------+-------------------------------+---------------------------+
|  Execution Metadata | Precise timestamps, durations,| Audio bytes only; minimal |
|                     | confidence scores, error codes| internal diagnostic stats |
+---------------------+-------------------------------+---------------------------+
```

---

## 2. Core SDK Class Architecture (`azure-cognitiveservices-speech`)

```
                  FOUNDRY RESOURCE CREDENTIALS & ENDPOINT
                                     |
                                     v
                  +-------------------------------------+
                  |          `SpeechConfig`             |
                  | - Endpoint URI (*.services.ai...)   |
                  | - Entra ID / API Key Auth           |
                  | - Voice Persona (e.g., StefanNeural)|
                  +-------------------------------------+
                                     |
         +---------------------------+---------------------------+
         |                                                       |
         v                                                       v
+------------------+                                    +------------------+
|  `AudioConfig`   |                                    |  `AudioConfig`   |
|  (Input Source)  |                                    |  (Output Sink)   |
|  - Microphones   |                                    |  - Speakers      |
|  - Input WAV file|                                    |  - Output MP3/WAV|
+------------------+                                    +------------------+
         |                                                       |
         v                                                       v
+------------------+                                    +------------------+
|`SpeechRecognizer`|                                    |`SpeechSynthesizer`|
| - recognize_once |                                    | - speak_text     |
| - Transcription  |                                    | - speak_ssml     |
+------------------+                                    +------------------+
```

---

## 3. Speech Synthesis Markup Language (SSML) Specification

When basic string-to-speech synthesis lacks required nuance, architects supply W3C standard SSML XML strings to `speak_ssml()`:

```xml
<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis"
       xmlns:mstts="https://www.w3.org/2001/mstts" xml:lang="en-US">
  <voice name="en-US-JennyNeural">
    <!-- 1. Expressive Emotional Style -->
    <mstts:express-as style="excited">
      Welcome to Contoso Travel!
    </mstts:express-as>

    <!-- 2. Precise Silence Insertion -->
    <break time="400ms"/>

    <!-- 3. Domain-Specific Pronunciation -->
    Your guide today is Dr.
    <phoneme alphabet="ipa" ph="faʊlkɹɒd">Foulkrod</phoneme>.

    <!-- 4. Normalized Interpretations -->
    Your confirmation zip code is
    <say-as interpret-as="digits">48111</say-as>.

    <!-- 5. Pitch & Speaking Rate Alterations -->
    <prosody rate="+10%" pitch="-2st">
      Have a wonderful adventure!
    </prosody>
  </voice>
</speak>
```

---

## 4. Implementation Walkthrough: Enterprise Voicemail Pipeline

```python
import os
import azure.cognitiveservices.speech as speechsdk

# 1. Configure Speech Infrastructure
endpoint = os.environ["AZURE_SPEECH_ENDPOINT"] # e.g. https://<res>.services.ai.azure.com
api_key = os.environ["AZURE_SPEECH_KEY"]

speech_config = speechsdk.SpeechConfig(subscription=api_key, endpoint=endpoint)
speech_config.speech_synthesis_voice_name = "en-US-StefanNeural"

# ==========================================
# PART A: TEXT-TO-SPEECH (GREETING SYNTHESIS)
# ==========================================
greeting_file = "voicemail/greeting.wav"
audio_output_config = speechsdk.audio.AudioOutputConfig(filename=greeting_file)

synthesizer = speechsdk.SpeechSynthesizer(
    speech_config=speech_config,
    audio_config=audio_output_config
)

greeting_text = (
    "Hi, this is Rob Foulkrod. I am currently teaching a class. "
    "Please leave a message and I will return your call promptly."
)

synth_result = synthesizer.speak_text(greeting_text)

if synth_result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
    print(f"[Synthesized Audio Generated]: {greeting_file}")
elif synth_result.reason == speechsdk.ResultReason.Canceled:
    cancellation = synth_result.cancellation_details
    print(f"[Error]: Speech synthesis canceled: {cancellation.error_details}")

# ==========================================
# PART B: SPEECH-TO-TEXT (MESSAGE TRANSCRIPTION)
# ==========================================
incoming_message_file = "voicemail/incoming_message.wav"
audio_input_config = speechsdk.audio.AudioConfig(filename=incoming_message_file)

recognizer = speechsdk.SpeechRecognizer(
    speech_config=speech_config,
    audio_config=audio_input_config
)

rec_result = recognizer.recognize_once()

if rec_result.reason == speechsdk.ResultReason.RecognizedSpeech:
    print(f"[Transcribed Text]: {rec_result.text}")
    print(f"[Audio Duration]: {rec_result.duration} ticks")
elif rec_result.reason == speechsdk.ResultReason.NoMatch:
    print("[Notice]: No speech could be recognized in audio stream.")
```

---

## 5. Summary & Verification Checklist

### 5.1 Key Takeaways

* **Deterministic Acoustic Delivery:** The Azure Speech SDK delivers fixed, reproducible audio synthesis and cost-effective transcription at massive enterprise scale.
* **Separation of Audio I/O:** `SpeechConfig` isolates credentials, endpoints, and neural voice selections; `AudioConfig` isolates physical hardware microphones, speakers, and disk files.
* **Execution Introspection:** Unlike raw LLM audio bytes, Azure Speech methods return explicit result structures containing duration ticks, recognition reasons, and cancellation details.
* **SSML Precision:** Use SSML to control phonemes, numbers (`say-as`), pauses, and neural expressive styles.

### 5.2 Practical Verification Checklist

| Status | Verification Step | Expected Outcome |
| :---: | :--- | :--- |
| [ ] | Instantiate `SpeechConfig` | Successfully configured with target endpoint and subscription credentials. |
| [ ] | Select Neural Voice | `speech_synthesis_voice_name` mapped to verified voice (e.g., `en-US-StefanNeural`). |
| [ ] | Synthesize to WAV File | `SpeechSynthesizer.speak_text()` generates valid acoustic WAV file on disk. |
| [ ] | Transcribe Audio File | `SpeechRecognizer.recognize_once()` extracts text with high linguistic accuracy. |
| [ ] | Inspect ResultReason Enum | Application logic explicitly handles `RecognizedSpeech`, `NoMatch`, and `Canceled`. |
| [ ] | Formulate SSML Payload | `speak_ssml()` executes without XML schema parsing faults. |
