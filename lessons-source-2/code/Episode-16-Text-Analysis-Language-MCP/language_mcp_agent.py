"""
AI-103 Episode 16: Text Analysis Agent with Azure Language MCP Server
Demonstrates invoking an agent with attached Language MCP tools.
"""

import os
import sys
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

load_dotenv()

def main() -> None:
    endpoint = os.getenv("AZURE_AI_PROJECT_ENDPOINT")
    agent_name = os.getenv("AZURE_AI_AGENT_NAME", "Text Analysis Agent")

    if not endpoint:
        print("[ERROR] AZURE_AI_PROJECT_ENDPOINT is not set in .env")
        sys.exit(1)

    print("=" * 65)
    print("  AI-103 Episode 16: Azure Language MCP Server Agent Client")
    print("=" * 65)

    client = AIProjectClient(endpoint=endpoint, credential=DefaultAzureCredential())

    try:
        agent = client.agents.get(agent_name=agent_name)
    except Exception as exc:
        print(f"Could not locate agent '{agent_name}': {exc}")
        print("Hint: Attach 'Azure Language in Foundry tools' to this agent in ai.azure.com.")
        sys.exit(1)

    conversation = client.agents.create_conversation()

    prompt = (
        "Extract all named entities and scrub any sensitive personal information from this report: "
        "'Pierre Dupont and I met at Contoso European Headquarters in Paris on July 14th. "
        "Pierre can be contacted at pierre.dupont@contoso.fr or via phone at +33 1 42 68 55 00.'"
    )

    print(f"User Query >\n\"{prompt}\"\n")
    print("Executing agent (offloading to Azure Language MCP Server)...")

    response = client.agents.create_and_run_conversation(
        conversation_id=conversation.id,
        agent_id=agent.id,
        content=prompt
    )

    print(f"\nAgent Response >\n{response.text}\n")

if __name__ == "__main__":
    main()
