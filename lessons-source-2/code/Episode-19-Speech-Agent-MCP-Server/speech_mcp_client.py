"""
AI-103 Episode 19: Azure Speech MCP Server Agent Client
Demonstrates audio synthesis via Speech MCP Server with Azure Blob Storage SAS persistence.
"""

import os
import sys
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

load_dotenv()

def main() -> None:
    endpoint = os.getenv("AZURE_AI_PROJECT_ENDPOINT")
    agent_name = os.getenv("AZURE_AI_AGENT_NAME", "Speech Agent")
    sas_url = os.getenv("AZURE_STORAGE_BLOB_SAS_URL")

    if not endpoint:
        print("[ERROR] AZURE_AI_PROJECT_ENDPOINT is not set in .env")
        sys.exit(1)

    print("=" * 65)
    print("  AI-103 Episode 19: Speech MCP Server with Cloud Blob Storage")
    print("=" * 65)

    client = AIProjectClient(endpoint=endpoint, credential=DefaultAzureCredential())

    try:
        agent = client.agents.get(agent_name=agent_name)
    except Exception as exc:
        print(f"Could not locate agent '{agent_name}': {exc}")
        print("Hint: Attach 'Azure Speech MCP server' with Storage SAS URL in ai.azure.com.")
        sys.exit(1)

    conversation = client.agents.create_conversation()

    user_query = (
        "Please synthesize this formal airport announcement using Sonia's neural voice: "
        "'Flight CP-104 to New York is now boarding at Gate B12. Please have your boarding passes ready.' "
        "Save the file and return the direct audio download URL."
    )

    print(f"User Query >\n\"{user_query}\"\n")
    print("Executing Speech Agent (streaming binary audio directly to Azure Blob Storage)...")

    response = client.agents.create_and_run_conversation(
        conversation_id=conversation.id,
        agent_id=agent.id,
        content=user_query
    )

    print(f"\nAgent Response >\n{response.text}\n")

if __name__ == "__main__":
    main()
