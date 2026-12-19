# AI-103 Episode 17: Develop a Speech-Capable Generative AI Application

> **Measurable Learning Objective:** By the end of this guide, you will be able to filter the Microsoft Foundry catalog for audio inferencing tasks, deploy `gpt-4o-mini-transcribe` and `gpt-4o-mini-tts` models, perform speech-to-text transcription over binary audio files, and synthesize expressive text-to-speech with stylistic instructions via the OpenAI client SDK.

---

## 1. The Acoustic Modality Frontier

* **Beyond Flat Text:** Pure text interfaces strip away human prosody—vocal inflection, urgency, emotional tone, and pacing.
* **Specialized Multimodal Architectures:** Out of over 11,000 models in the Foundry catalog, only specialized multimodal audio models process acoustic waveforms directly:
  * **Ingress (Speech-to-Text):** Ingests raw binary waveforms and outputs normalized linguistic transcripts.
  * **Egress (Text-to-Speech):** Ingests text strings alongside prosodic guidance (e.g., `"speak in a serious tone"`) and streams back synthetic binary audio bytes.

```
+---------------------------------------------------------------------------------+
|                       ACOUSTIC MULTIMODAL INFERENCE TASKS                       |
+---------------------------------------------------------------------------------+
|  INFERENCING TASK   | TARGET DEPLOYMENT MODEL       | INPUT -> OUTPUT FORMAT    |
+---------------------+-------------------------------+---------------------------+
|  Speech-to-Text     | `gpt-4o-mini-transcribe`      | Binary Audio (WAV / MP3)  |
|                     |                               | -> Normalized Text String |
+---------------------+-------------------------------+---------------------------+
|  Text-to-Speech     | `gpt-4o-mini-tts`             | Text String + Voice Style |
|                     |                               | -> Binary Audio Stream    |
+---------------------------------------------------------------------------------+
```

```
                          MULTIMODAL AUDIO PIPELINE
                                      |
[ USER SPEECH (WAV) ]
         |
         v
+-----------------------------------------------------------------------+
|  `gpt-4o-mini-transcribe` (Speech-to-Text Model)                      |
|  - Consumes binary acoustic bytes                                     |
|  - Inferences phonemes, words, and punctuation                        |
+-----------------------------------------------------------------------+
         |
         | Transcribed Text Payload
         v
+-----------------------------------------------------------------------+
|  CORE AGENT REASONING / CHAT COMPLETION                               |
|  - Formulates response text and determines prosodic instructions      |
+-----------------------------------------------------------------------+
         |
         | Response Text + Tone Directives
         v
+-----------------------------------------------------------------------+
|  `gpt-4o-mini-tts` (Text-to-Speech Model)                             |
|  - Synthesizes vocal acoustics with selected voice persona            |
+-----------------------------------------------------------------------+
         |
         v
[ SYNTHESIZED SPEECH (MP3) ]
```

---

## 2. Model Discovery & Deployment in Foundry Portal

1. **Locate Speech-to-Text Model:**
   * Navigate to **Discover > Models**.
   * In the **Inference Task** filter, select **Speech-to-text**.
   * Deploy **`gpt-4o-mini-transcribe`** to a Standard Global endpoint.
2. **Locate Text-to-Speech Model:**
   * Re-filter **Inference Task** by **Text to speech**.
   * Deploy **`gpt-4o-mini-tts`** to a Standard Global endpoint.
3. **Retrieve Model Endpoints:** Copy the Azure OpenAI endpoint URI from the **Build > Models** tab.

---

## 3. Implementation Walkthrough: Speech Synthesis (TTS)

```python
import os
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

# 1. Initialize Entra ID Token Provider
credential = DefaultAzureCredential()
token_provider = get_bearer_token_provider(
    credential,
    "https://cognitiveservices.azure.com/.default"
)

# 2. Instantiate OpenAI Client targeting Azure OpenAI Model Endpoint
client = OpenAI(
    base_url=os.environ["AZURE_OPENAI_ENDPOINT"], # e.g. https://<res>.openai.azure.com/openai/v1
    azure_ad_token_provider=token_provider
)

# 3. Stream Synthetic Speech with Expressive Prosodic Guidance
output_file_path = "output/speech.mp3"

with client.audio.speech.with_streaming_response.create(
    model="gpt-4o-mini-tts",
    voice="alloy", # Options: alloy, echo, fable, onyx, nova, shimmer
    input="Security clearance confirmed. My voice is my passport.",
    extra_body={
        "instructions": "Speak in a calm, authoritative, and serious tone."
    }
) as response:
    response.stream_to_file(output_file_path)

print(f"[Acoustic Audio Saved]: {output_file_path}")
```

---

## 4. Implementation Walkthrough: Speech Transcription (STT)

```python
import os
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

# 1. Initialize Client
credential = DefaultAzureCredential()
token_provider = get_bearer_token_provider(credential, "https://cognitiveservices.azure.com/.default")
client = OpenAI(base_url=os.environ["AZURE_OPENAI_ENDPOINT"], azure_ad_token_provider=token_provider)

# 2. Ingest Binary Audio Waveform
audio_file_path = "input/speech.wav"

with open(audio_file_path, "rb") as audio_stream:
    transcript = client.audio.transcriptions.create(
        model="gpt-4o-mini-transcribe",
        file=audio_stream,
        response_format="text"
    )

# 3. Print Transcribed Linguistic Output
print(f"[Transcribed Text]: {transcript}")
```

---

## 5. Summary & Verification Checklist

### 5.1 Key Takeaways

* **Task-Based Filtering:** Use Foundry catalog inferencing task filters (`Speech-to-text` and `Text to speech`) to isolate acoustic models from general LLMs.
* **Expressive Speech Generation:** Modern TTS models like `gpt-4o-mini-tts` accept explicit behavioral instructions (tone, emotion, pacing) alongside the input text payload.
* **Binary Stream Handling:** Text-to-speech returns raw binary audio buffers (`audio/mpeg`); use `with_streaming_response.create()` and `stream_to_file()` to prevent memory buffering bottlenecks.
* **Unified Client Surface:** Both transcription and synthesis operate through the standard OpenAI client's `client.audio` interface targeting Azure endpoints.

### 5.2 Practical Verification Checklist

| Status | Verification Step | Expected Outcome |
| :---: | :--- | :--- |
| [ ] | Deploy Transcription Model | `gpt-4o-mini-transcribe` deployment verified active in Foundry portal. |
| [ ] | Deploy Synthesis Model | `gpt-4o-mini-tts` deployment verified active in Foundry portal. |
| [ ] | Configure Entra ID RBAC | Client identity granted `Cognitive Services OpenAI User` role. |
| [ ] | Test Speech Synthesis | Script streams binary audio and writes valid `speech.mp3` file to disk. |
| [ ] | Test Audio Transcription | Script uploads `speech.wav` and extracts accurate punctuation-rich string. |
| [ ] | Prosodic Tone Validation | Synthesized audio reflects specified instruction mood (e.g., serious vs. cheerful). |
