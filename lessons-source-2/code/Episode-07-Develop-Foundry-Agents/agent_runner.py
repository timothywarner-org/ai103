"""
AI-103 Episode 7: Foundry Agent Service Client
Executes threaded agent runs and downloads generated file artifacts.
"""

import os
import sys
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

load_dotenv()

def main() -> None:
    endpoint = os.getenv("AZURE_AI_PROJECT_ENDPOINT")
    agent_name = os.getenv("AZURE_AI_AGENT_NAME", "IT Support Agent")

    if not endpoint:
        print("[ERROR] AZURE_AI_PROJECT_ENDPOINT is not set in .env")
        sys.exit(1)

    print("=" * 65)
    print("  AI-103 Episode 7: Foundry Agent Service Execution")
    print("=" * 65)

    # 1. Initialize Client with Entra ID
    credential = DefaultAzureCredential()
    project_client = AIProjectClient(endpoint=endpoint, credential=credential)

    print(f"Connecting to Foundry Project: {endpoint}")
    print(f"Locating Agent: '{agent_name}'...")

    try:
        agent = project_client.agents.get(agent_name=agent_name)
        print(f"✓ Found Agent ID: {agent.id}")
    except Exception as exc:
        print(f"✗ Failed to locate agent '{agent_name}': {exc}")
        print("Hint: Ensure the agent has been created in the Foundry Portal (ai.azure.com).")
        sys.exit(1)

    # 2. Create Server-Side Conversation Thread
    print("\nCreating managed conversation thread...")
    conversation = project_client.agents.create_conversation()
    print(f"✓ Active Conversation ID: {conversation.id}")

    # 3. Submit Agentic Task
    user_prompt = "Generate a summary of system metrics and provide a line chart showing CPU utilization over 80%."
    print(f"\nUser > {user_prompt}")
    print("Executing agentic loop...")

    try:
        response = project_client.agents.create_and_run_conversation(
            conversation_id=conversation.id,
            agent_id=agent.id,
            content=user_prompt
        )

        print(f"\nAgent > {response.text}\n")

        # 4. Download Generated Artifacts (if any)
        if hasattr(response, "file_references") and response.file_references:
            os.makedirs("artifacts", exist_ok=True)
            print("--- Downloading Generated File Artifacts ---")
            for file_ref in response.file_references:
                file_bytes = project_client.agents.download_file(file_id=file_ref.file_id)
                output_path = os.path.join("artifacts", file_ref.filename)
                with open(output_path, "wb") as f:
                    f.write(file_bytes)
                print(f"✓ Saved Artifact: {output_path}")

    except Exception as exc:
        print(f"Execution failed: {exc}")

if __name__ == "__main__":
    main()
