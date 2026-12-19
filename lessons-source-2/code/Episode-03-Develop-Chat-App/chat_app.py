"""
AI-103 Episode 3: Non-Blocking Asynchronous Chat App
Implements conversation state tracking via OpenAI Responses API.
"""

import asyncio
import os
import sys
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import AsyncOpenAI

load_dotenv()

SYSTEM_INSTRUCTIONS = """
You are Contoso Enterprise Assistant, a professional, concise, and helpful AI concierge.
Answer questions directly and maintain stateful conversational awareness.
"""

async def main() -> None:
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4.1")

    if not endpoint:
        print("[ERROR] AZURE_OPENAI_ENDPOINT is not set in .env")
        sys.exit(1)

    print("=" * 65)
    print("  AI-103 Episode 3: Asynchronous Chat Loop (Responses API)")
    print("=" * 65)
    print(f"Connecting to: {endpoint}")
    print(f"Model Deployment: {deployment_name}")
    print("Type 'exit' or 'quit' to end session. Type '/inspect' to view thread state.\n")

    # Initialize Entra ID Token Provider
    token_provider = get_bearer_token_provider(
        DefaultAzureCredential(), "https://cognitiveservices.azure.com/.default"
    )

    client = AsyncOpenAI(
        base_url=endpoint,
        azure_ad_token_provider=token_provider
    )

    last_response_id: str | None = None
    turn_count = 0

    while True:
        try:
            user_input = input("User > ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nSession terminated.")
            break

        if not user_input:
            continue

        if user_input.lower() in ["exit", "quit"]:
            print("Goodbye!")
            break

        if user_input == "/inspect":
            print(f"\n[Thread Inspection]:")
            print(f" - Turn Count: {turn_count}")
            print(f" - Server-Side Response ID Bookmark: {last_response_id or 'None (Fresh Thread)'}\n")
            continue

        turn_count += 1

        try:
            # Execute request with server-side thread linking
            response = await client.responses.create(
                model=deployment_name,
                instructions=SYSTEM_INSTRUCTIONS,
                input=user_input,
                previous_response_id=last_response_id,
                temperature=0.2,
                max_output_tokens=500
            )

            print(f"\nAgent > {response.output_text}\n")
            # Update bookmark pointer
            last_response_id = response.id

        except Exception as exc:
            print(f"\n[Error executing Responses API]: {exc}\n")

if __name__ == "__main__":
    asyncio.run(main())
