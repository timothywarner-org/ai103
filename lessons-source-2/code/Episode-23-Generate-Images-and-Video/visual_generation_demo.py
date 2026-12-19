"""
AI-103 Episode 23: Image and Video Generation Pipeline
Demonstrates FLUX.1 still image synthesis and Sora 2 async video polling.
"""

import base64
import os
import sys
import time
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

load_dotenv()

def main() -> None:
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    image_model = os.getenv("IMAGE_GENERATION_MODEL", "FLUX.1-context-pro")
    video_model = os.getenv("VIDEO_GENERATION_MODEL", "sora-2")

    if not endpoint:
        print("[ERROR] AZURE_OPENAI_ENDPOINT is not set in .env")
        sys.exit(1)

    print("=" * 65)
    print("  AI-103 Episode 23: Image & Video Generation Pipeline")
    print("=" * 65)

    token_provider = get_bearer_token_provider(
        DefaultAzureCredential(), "https://cognitiveservices.azure.com/.default"
    )
    client = OpenAI(base_url=endpoint, azure_ad_token_provider=token_provider)
    os.makedirs("output", exist_ok=True)

    # ========================================================
    # 1. TEXT-TO-IMAGE GENERATION
    # ========================================================
    print(f"\n[1/2] Generating Still Image via '{image_model}'...")
    image_prompt = "A high-tech automated greenhouse with autonomous robots inspecting vibrant strawberry crops under warm sunset lighting."
    print(f"Prompt: \"{image_prompt}\"")

    try:
        img_res = client.images.generate(
            model=image_model,
            prompt=image_prompt,
            n=1,
            size="1024x1024"
        )
        b64_json = img_res.data[0].b64_json
        if b64_json:
            image_bytes = base64.b64decode(b64_json)
            output_img = os.path.join("output", "generated_greenhouse.png")
            with open(output_img, "wb") as f:
                f.write(image_bytes)
            print(f"✓ Image saved to disk: {output_img}")
        else:
            print(f"✓ Image URL returned: {img_res.data[0].url}")
    except Exception as exc:
        print(f"Image generation failed or model not provisioned: {exc}")

    # ========================================================
    # 2. TEXT-TO-VIDEO ASYNCHRONOUS GENERATION & POLLING
    # ========================================================
    print(f"\n[2/2] Initiating Video Generation via '{video_model}'...")
    video_prompt = "Cinematic camera panning across a serene mountain lake at sunrise with golden mist rising from the calm surface."
    print(f"Prompt: \"{video_prompt}\"")

    try:
        job = client.videos.create(
            model=video_model,
            prompt=video_prompt,
            size="1280x720",
            seconds=4
        )
        print(f"✓ Video rendering job enqueued: ID = {job.id}")
        print("Polling job status (video generation typically requires 60-120s)...")

        poll_count = 0
        while True:
            status_obj = client.videos.retrieve(job.id)
            status = status_obj.status
            print(f"  -> Status at T+{poll_count*15}s: {status}")

            if status == "completed":
                print("\n✓ Video rendering completed! Downloading binary payload...")
                video_bytes = client.videos.download_content(job.id)
                output_vid = os.path.join("output", "scenic_lake.mp4")
                with open(output_vid, "wb") as f:
                    f.write(video_bytes)
                print(f"✓ Video saved to disk: {output_vid}")
                break
            elif status in ["failed", "canceled"]:
                print(f"✗ Video generation ended with terminal state: {status}")
                break

            time.sleep(15)
            poll_count += 1
            if poll_count > 12: # 3 minute timeout
                print("Polling timed out.")
                break

    except Exception as exc:
        print(f"Video generation failed or model not provisioned: {exc}")

if __name__ == "__main__":
    main()
