"""
AI-103 Episode 22: Multimodal Visual Reasoning Chat App
Demonstrates image ingestion via remote URL and local Base64 Data URL.
"""

import base64
import os
import sys
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

load_dotenv()

def encode_image_to_data_url(file_path: str, mime_type: str = "image/png") -> str:
    """Converts a local binary image into a base64 Data URL."""
    with open(file_path, "rb") as image_file:
        encoded_bytes = base64.b64encode(image_file.read()).decode("utf-8")
        return f"data:{mime_type};base64,{encoded_bytes}"

def main() -> None:
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4.1")

    if not endpoint:
        print("[ERROR] AZURE_OPENAI_ENDPOINT is not set in .env")
        sys.exit(1)

    print("=" * 65)
    print("  AI-103 Episode 22: Multimodal Visual Ingestion & Reasoning")
    print("=" * 65)

    token_provider = get_bearer_token_provider(
        DefaultAzureCredential(), "https://cognitiveservices.azure.com/.default"
    )
    client = OpenAI(base_url=endpoint, azure_ad_token_provider=token_provider)

    # ========================================================
    # 1. REMOTE IMAGE URL INGESTION
    # ========================================================
    print("\n--- 1. Ingesting Remote Cloud Image URL ---")
    remote_image_url = "https://raw.githubusercontent.com/Azure-Samples/cognitive-services-sample-data-files/master/ComputerVision/Images/faces.jpg"
    prompt_remote = "Describe the individuals, facial expressions, and overall scene composition in this photograph."

    print(f"Image Source: {remote_image_url}")
    print(f"Prompt: \"{prompt_remote}\"")

    try:
        res_remote = client.chat.completions.create(
            model=deployment_name,
            messages=[
                {"role": "system", "content": "You are an expert visual accessibility describer."},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt_remote},
                        {"type": "image_url", "image_url": {"url": remote_image_url}}
                    ]
                }
            ],
            max_tokens=200
        )
        print(f"\nModel Analysis >\n{res_remote.choices[0].message.content.strip()}\n")
    except Exception as exc:
        print(f"Remote visual inference failed: {exc}")

    # ========================================================
    # 2. LOCAL BASE64 DATA URL INGESTION
    # ========================================================
    print("--- 2. Ingesting Local File via Base64 Data URL ---")
    local_file = "sample_produce.png"

    if os.path.exists(local_file):
        data_url = encode_image_to_data_url(local_file, mime_type="image/png")
        print(f"Local file encoded successfully ({len(data_url)} chars).")

        prompt_local = "Inspect this image pixel data. Confirm if it is a valid visual graphic or placeholder and describe its attributes."

        try:
            res_local = client.chat.completions.create(
                model=deployment_name,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt_local},
                            {"type": "image_url", "image_url": {"url": data_url}}
                        ]
                    }
                ],
                max_tokens=150
            )
            print(f"\nModel Analysis >\n{res_local.choices[0].message.content.strip()}\n")
        except Exception as exc:
            print(f"Local base64 visual inference failed: {exc}")
    else:
        print(f"Skipping local test: '{local_file}' not found.")

if __name__ == "__main__":
    main()
