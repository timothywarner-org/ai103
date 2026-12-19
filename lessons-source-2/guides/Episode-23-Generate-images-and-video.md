# AI-103 Episode 23: Generate Images and Video

> **Measurable Learning Objective:** By the end of this guide, you will be able to filter and deploy image and video generation models (FLUX.1 and Sora 2) in Microsoft Foundry, invoke `client.images.generate()` to decode base64 image data, implement asynchronous polling loops for `client.videos.create()`, apply the `client.videos.remix` pattern, and generate video from static image references.

---

## 1. The Generative Visual Spectrum

* **From Consumption to Creation:** While Episode 22 focused on reading and reasoning over existing images, Episode 23 explores autoregressive and diffusion models that synthesize new high-resolution still images and video sequences from text prompts.

```
+---------------------------------------------------------------------------------+
|                       VISUAL GENERATION MODEL TAXONOMY                          |
+---------------------------------------------------------------------------------+
|  MODALITY           | INFERENCE TASK FILTER         | CANDIDATE FOUNDRY MODELS  |
+---------------------+-------------------------------+---------------------------+
|  Still Image        | `Text to image`               | `FLUX.1-context-pro`,     |
|  Generation         |                               | `DALL-E 3`, `GPT Image`   |
+---------------------+-------------------------------+---------------------------+
|  Temporal Video     | `Video Generation`            | `Sora 2`                  |
|  Generation         |                               |                           |
+---------------------------------------------------------------------------------+
```

---

## 2. Image Generation Architecture (`client.images`)

Image generation requests complete synchronously within seconds:

```
+---------------+                    +---------------+                    +---------------+
| CLIENT APP    |                    | FOUNDRY MODEL |                    | LOCAL DISK    |
+---------------+                    +---------------+                    +---------------+
        |                                    |                                    |
        | 1. `client.images.generate()`      |                                    |
        |    (Prompt, Size, Count)           |                                    |
        |----------------------------------->|                                    |
        |                                    | 2. Diffusion model synthesizes     |
        |                                    |    pixels & encodes base64         |
        | 3. Returns `data[0].b64_json`      |                                    |
        |<-----------------------------------|                                    |
        |                                                                         |
        | 4. Decode base64 bytes and stream to local `.png`                       |
        |------------------------------------------------------------------------>|
```

---

## 3. Video Generation Architecture: The Asynchronous Polling Lifecycle

Because multi-second video rendering requires extensive temporal GPU computation, video generation is strictly **asynchronous**:

```
+---------------+                    +---------------+                    +---------------+
| CLIENT APP    |                    | FOUNDRY MODEL |                    | LOCAL DISK    |
+---------------+                    +---------------+                    +---------------+
        |                                    |                                    |
        | 1. `client.videos.create()`        |                                    |
        |    (Prompt, Model, Size, Seconds)  |                                    |
        |----------------------------------->|                                    |
        |                                    | 2. Enqueues job & returns Job ID   |
        | 3. Receives initial Job Object     |                                    |
        |<-----------------------------------|                                    |
        |                                    |                                    |
        | 4. Poll: `videos.retrieve(job_id)` |                                    |
        |    (Loop every 20s while pending)  |                                    |
        |----------------------------------->|                                    |
        |                                    |                                    |
        | 5. Job Status == 'completed'       |                                    |
        |<-----------------------------------|                                    |
        |                                    |                                    |
        | 6. `videos.download_content(job_id)|                                    |
        |----------------------------------->|                                    |
        |                                    | 7. Streams raw MP4 video bytes     |
        | 8. Receives MP4 binary stream      |                                    |
        |<-----------------------------------|                                    |
        |                                                                         |
        | 9. Write binary stream to `output.mp4`                                  |
        |------------------------------------------------------------------------>|
```

---

## 4. Advanced Video Generation Patterns

```
                          VIDEO SYNTHESIS PATTERNS
                                     |
         +---------------------------+---------------------------+
         |                                                       |
         v                                                       v
[ VIDEO REMIX (`videos.remix`) ]            [ IMAGE-TO-VIDEO (`input_reference`) ]
  * Ingests parent `video_id`                 * Ingests 2D still image file
  * Applies delta prompt (e.g., color shift)  * Prompt guides kinetic animation
  * Preserves underlying scene geometry       * Synthesizes smooth camera pan / motion
```

---

## 5. Implementation Walkthrough

### 5.1 Still Image Generation with Base64 Decoding

```python
import base64
import os
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

# 1. Initialize Client
credential = DefaultAzureCredential()
token_provider = get_bearer_token_provider(credential, "https://cognitiveservices.azure.com/.default")
client = OpenAI(base_url=os.environ["AZURE_OPENAI_ENDPOINT"], azure_ad_token_provider=token_provider)

# 2. Dispatch Image Generation Request
prompt = "A retro robot eating a slice of pizza in a cozy Italian restaurant, warm lighting."

response = client.images.generate(
    model="FLUX.1-context-pro",
    prompt=prompt,
    n=1,
    size="1024x1024"
)

# 3. Extract Base64 JSON and Write to Disk
b64_payload = response.data[0].b64_json
image_bytes = base64.b64decode(b64_payload)

output_path = "images/robot_pizza.png"
with open(output_path, "wb") as f:
    f.write(image_bytes)

print(f"[Image Successfully Generated]: {output_path}")
```

### 5.2 Video Generation with Asynchronous Polling & Remix

```python
import os
import time
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

client = OpenAI(
    base_url=os.environ["AZURE_OPENAI_ENDPOINT"],
    azure_ad_token_provider=get_bearer_token_provider(DefaultAzureCredential(), "https://cognitiveservices.azure.com/.default")
)

# Helper: Wait for Video Job to Complete
def poll_video_job(job_id: str, poll_interval_sec: int = 20) -> str:
    print(f"[Polling Job {job_id}...]")
    while True:
        status_obj = client.videos.retrieve(job_id)
        print(f" - Status: {status_obj.status}")
        if status_obj.status in ["completed", "failed", "canceled"]:
            return status_obj.status
        time.sleep(poll_interval_sec)

# 1. Create Baseline Video (Text-to-Video)
initial_job = client.videos.create(
    model="sora-2",
    prompt="Peaceful mountain lake at sunrise with mist rising from water in cool blue-green tones.",
    size="1280x720",
    seconds=4
)

if poll_video_job(initial_job.id) == "completed":
    video_bytes = client.videos.download_content(initial_job.id)
    with open("videos/lake_morning.mp4", "wb") as f:
        f.write(video_bytes)
    print("[Base Video Saved]: videos/lake_morning.mp4")

# 2. Remix Existing Video (Palette Shift)
remix_job = client.videos.remix(
    video_id=initial_job.id,
    prompt="Shift color palette to warm sunset tones with dramatic golden light."
)

if poll_video_job(remix_job.id) == "completed":
    remix_bytes = client.videos.download_content(remix_job.id)
    with open("videos/lake_sunset_remix.mp4", "wb") as f:
        f.write(remix_bytes)
    print("[Remixed Video Saved]: videos/lake_sunset_remix.mp4")
```

---

## 6. Summary & Verification Checklist

### 6.1 Key Takeaways

* **Dedicated Generative Models:** Standard LLMs (like GPT-4.1) cannot generate images or video; deploy specialized models like FLUX.1 or Sora 2.
* **Base64 Payload Handling:** Image generation APIs return Base64 JSON strings (`response.data[0].b64_json`) requiring local decoding into binary file streams.
* **Asynchronous Execution Pattern:** Video generation requires polling loops using `client.videos.retrieve()` until reaching terminal states (`completed`, `failed`, `canceled`).
* **Iterative Remixing:** Use `client.videos.remix()` to adjust styling, lighting, and camera instructions on existing videos without re-rendering scenes from scratch.

### 6.2 Practical Verification Checklist

| Status | Verification Step | Expected Outcome |
| :---: | :--- | :--- |
| [ ] | Deploy FLUX.1 Model | Image generation model active under Foundry **Build > Models**. |
| [ ] | Deploy Sora 2 Model | Video generation model deployed under Foundry endpoints. |
| [ ] | Execute Image Generation | Script decodes base64 payload and writes valid PNG/JPEG file. |
| [ ] | Video Polling Execution | Polling loop successfully monitors `videos.retrieve()` status every 20 seconds. |
| [ ] | Video Content Download | `videos.download_content()` streams binary payload to local MP4. |
| [ ] | Execute Video Remix | Remix call references prior video ID and applies modified prompt. |
