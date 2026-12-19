"""
AI-103 Episode 24: Azure Content Understanding Image Analysis Client
Demonstrates structured typed metadata extraction from image bytes.
"""

import os
import sys
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential

load_dotenv()

def main() -> None:
    endpoint = os.getenv("AZURE_CONTENT_UNDERSTANDING_ENDPOINT")
    analyzer_id = os.getenv("AZURE_CONTENT_ANALYZER_ID", "wildlife-analyzer")

    if not endpoint:
        print("[ERROR] AZURE_CONTENT_UNDERSTANDING_ENDPOINT is not set in .env")
        sys.exit(1)

    print("=" * 65)
    print("  AI-103 Episode 24: Azure Content Understanding Image Analyzer")
    print("=" * 65)

    image_path = "sample_inventory.png"
    if not os.path.exists(image_path):
        print(f"[ERROR]: Sample file '{image_path}' not found.")
        sys.exit(1)

    with open(image_path, "rb") as f:
        image_bytes = f.read()

    print(f"Connecting to Endpoint: {endpoint}")
    print(f"Target Analyzer ID:     '{analyzer_id}'")
    print(f"Ingesting Binary File:  '{image_path}' ({len(image_bytes)} bytes)...\n")

    try:
        from azure.ai.contentunderstanding import ContentUnderstandingClient

        client = ContentUnderstandingClient(endpoint=endpoint, credential=DefaultAzureCredential())
        print(f"Dispatching poller to Analyzer '{analyzer_id}'...")

        poller = client.begin_analyze(analyzer_id=analyzer_id, file=image_bytes)
        result = poller.result()

        print("\n" + "=" * 65)
        print("  ANALYSIS EXTRACTION RESULTS")
        print("=" * 65)

        content_item = result.contents[0]
        fields = content_item.fields

        desc = fields.get("description", {}).value if hasattr(fields.get("description", {}), "value") else str(fields.get("description"))
        tags = fields.get("tags", {}).value if hasattr(fields.get("tags", {}), "value") else fields.get("tags", [])

        print(f"\n[Extracted Description]:\n  {desc}\n")
        print(f"[Extracted Tags]:")
        if isinstance(tags, list):
            for tag in tags:
                val = tag.value if hasattr(tag, "value") else str(tag)
                print(f"  - {val}")
        else:
            print(f"  {tags}")

    except Exception as exc:
        print(f"Content Understanding invocation failed or analyzer not deployed: {exc}")

if __name__ == "__main__":
    main()
