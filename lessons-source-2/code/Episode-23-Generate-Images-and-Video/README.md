# Episode 23: Generate Images and Video

## Overview
This module demonstrates visual media generation using Azure OpenAI and Foundry models:
1. **Still Image Diffusion (`FLUX.1-context-pro` / `DALL-E 3`)**: Dispatches textual prompts and decodes returned Base64 JSON strings into local PNG files.
2. **Asynchronous Video Generation (`Sora 2`)**: Initiates video rendering jobs, implements a non-blocking status polling loop, streams binary MP4 video bytes to disk, and applies the `client.videos.remix` pattern.

---

## Setup & Configuration

1. Navigate to this directory:
   ```bash
   cd /Users/sev1pi/Downloads/transcripts/AI-103/code/Episode-23-Generate-Images-and-Video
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
   IMAGE_GENERATION_MODEL=FLUX.1-context-pro
   VIDEO_GENERATION_MODEL=sora-2
   ```

---

## Running the Visual Generation Demo

Execute the script:
```bash
python visual_generation_demo.py
```

### Script Execution Sequence
1. Generates still image and saves to `output/generated_image.png`.
2. Initiates asynchronous video generation job for a 4-second cinematic clip.
3. Polls job status until `completed` and downloads `output/scenic_lake.mp4`.
