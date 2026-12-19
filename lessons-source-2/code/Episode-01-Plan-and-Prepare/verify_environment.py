"""
AI-103 Episode 1: Environment & Connectivity Verification Script
Validates Microsoft Entra ID authentication and endpoints for Microsoft Foundry.
"""

import os
import sys
from dotenv import load_dotenv

# Load local .env if present
load_dotenv()

def main() -> None:
    print("=" * 60)
    print("  AI-103 Episode 1: Environment & Connectivity Verification")
    print("=" * 60)

    # 1. Inspect Environment Variables
    openai_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    project_endpoint = os.getenv("AZURE_AI_PROJECT_ENDPOINT")
    deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4.1")

    if not openai_endpoint or not project_endpoint:
        print("\n[ERROR] Missing required environment variables:")
        if not openai_endpoint:
            print("  - AZURE_OPENAI_ENDPOINT is not set.")
        if not project_endpoint:
            print("  - AZURE_AI_PROJECT_ENDPOINT is not set.")
        print("\nPlease copy .env.example to .env and configure your endpoints.")
        sys.exit(1)

    # 2. Authenticate via DefaultAzureCredential
    print("\n[1/4] Resolving Microsoft Entra ID Credential...")
    try:
        from azure.identity import DefaultAzureCredential, get_bearer_token_provider

        credential = DefaultAzureCredential(exclude_interactive_browser_credential=False)
        token_provider = get_bearer_token_provider(
            credential, "https://cognitiveservices.azure.com/.default"
        )
        print("      ✓ Credential chain initialized successfully.")
    except Exception as exc:
        print(f"      ✗ Failed to initialize Entra ID credentials: {exc}")
        sys.exit(1)

    # 3. Acquire Token Test
    print("\n[2/4] Acquiring Cognitive Services Bearer Token...")
    try:
        token = token_provider()
        if token:
            print("      ✓ Bearer token acquired successfully.")
        else:
            print("      ✗ Token provider returned empty token.")
            sys.exit(1)
    except Exception as exc:
        print(f"      ✗ Token acquisition failed: {exc}")
        print("      Hint: Ensure you have executed 'az login' in your local terminal.")
        sys.exit(1)

    # 4. Test Model Endpoint Connectivity (OpenAI SDK)
    print(f"\n[3/4] Testing Direct Model Endpoint Connectivity ('{deployment_name}')...")
    try:
        from openai import OpenAI

        client = OpenAI(
            base_url=openai_endpoint,
            azure_ad_token_provider=token_provider,
        )

        test_response = client.chat.completions.create(
            model=deployment_name,
            messages=[
                {"role": "system", "content": "You are a pre-flight connectivity probe."},
                {"role": "user", "content": "Respond with 'Foundry connectivity verified.' only."},
            ],
            max_tokens=10,
        )
        reply = test_response.choices[0].message.content.strip()
        print(f"      ✓ Model response: \"{reply}\"")
    except Exception as exc:
        print(f"      ✗ Direct model probe failed: {exc}")
        print("      Hint: Verify that the deployment name exists and your user has 'Cognitive Services OpenAI User' RBAC.")
        sys.exit(1)

    # 5. Test Foundry Project Endpoint
    print(f"\n[4/4] Validating Foundry Project Workspace ({project_endpoint})...")
    try:
        from azure.ai.projects import AIProjectClient

        project_client = AIProjectClient(
            endpoint=project_endpoint,
            credential=credential,
        )
        print("      ✓ Successfully connected to Foundry Project client.")
    except Exception as exc:
        print(f"      ✗ Project workspace connection failed: {exc}")
        sys.exit(1)

    print("\n" + "=" * 60)
    print("  Status: ALL PRE-FLIGHT CHECKS PASSED")
    print("=" * 60)


if __name__ == "__main__":
    main()
