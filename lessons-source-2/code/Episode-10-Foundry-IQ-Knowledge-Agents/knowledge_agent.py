"""
AI-103 Episode 10: Foundry IQ Knowledge Agent Client
Queries an agent attached to an Azure AI Search Knowledge Base and parses citations.
"""

import os
import sys
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPApprovalResponse

load_dotenv()

def main() -> None:
    endpoint = os.getenv("AZURE_AI_PROJECT_ENDPOINT")
    agent_name = os.getenv("AZURE_AI_AGENT_NAME", "Product Expert Agent")

    if not endpoint:
        print("[ERROR] AZURE_AI_PROJECT_ENDPOINT is not set in .env")
        sys.exit(1)

    print("=" * 65)
    print("  AI-103 Episode 10: Foundry IQ Grounded Knowledge Ingestion")
    print("=" * 65)

    client = AIProjectClient(endpoint=endpoint, credential=DefaultAzureCredential())

    try:
        agent = client.agents.get(agent_name=agent_name)
    except Exception as exc:
        print(f"Could not locate agent '{agent_name}': {exc}")
        print("Hint: Provision the agent with attached Foundry IQ Knowledge Base in ai.azure.com.")
        sys.exit(1)

    conversation = client.agents.create_conversation()

    query = "What specific weatherproofing specifications does the Contoso Alpine Shield 4-person tent have?"
    print(f"User Query > {query}\n")

    run_res = client.agents.create_and_run_conversation(
        conversation_id=conversation.id,
        agent_id=agent.id,
        content=query
    )

    # Handle automatic knowledge query approval if required
    while run_res.status == "requires_action":
        if run_res.required_action.type == "mcp_approval_request":
            req = run_res.required_action.mcp_approval_request
            print(f"[Authorizing Knowledge Retrieval]: {req.tool_name}")
            approval = MCPApprovalResponse(approved=True, item_id=req.id)
            run_res = client.agents.submit_mcp_approval(
                conversation_id=conversation.id,
                run_id=run_res.id,
                approvals=[approval]
            )
        else:
            break

    print(f"Agent Response >\n{run_res.text}\n")

if __name__ == "__main__":
    main()
