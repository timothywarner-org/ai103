"""
AI-103 Episode 9: Foundry MCP Agent Client
Connects to an MCP-enabled agent and executes the Human-in-the-Loop approval loop.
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
    agent_name = os.getenv("AZURE_AI_AGENT_NAME", "Documentation Agent")

    if not endpoint:
        print("[ERROR] AZURE_AI_PROJECT_ENDPOINT is not set in .env")
        sys.exit(1)

    print("=" * 65)
    print("  AI-103 Episode 9: MCP Tool Execution & HITL Approval Loop")
    print("=" * 65)

    client = AIProjectClient(endpoint=endpoint, credential=DefaultAzureCredential())

    try:
        agent = client.agents.get(agent_name=agent_name)
    except Exception as exc:
        print(f"Could not locate agent '{agent_name}': {exc}")
        sys.exit(1)

    conversation = client.agents.create_conversation()

    user_query = "What Azure CLI command provisions a Container App with a system-assigned identity?"
    print(f"User > {user_query}")

    run_res = client.agents.create_and_run_conversation(
        conversation_id=conversation.id,
        agent_id=agent.id,
        content=user_query
    )

    # Human-in-the-loop approval interception
    while run_res.status == "requires_action":
        if run_res.required_action.type == "mcp_approval_request":
            req = run_res.required_action.mcp_approval_request
            print(f"\n[HITL Security Interception]:")
            print(f" - Agent requests approval to invoke MCP tool: '{req.tool_name}'")
            print(f" - Action ID: {req.id}")

            # Operator confirms execution
            print(" -> Operator Decision: APPROVED")
            approval = MCPApprovalResponse(approved=True, item_id=req.id)

            run_res = client.agents.submit_mcp_approval(
                conversation_id=conversation.id,
                run_id=run_res.id,
                approvals=[approval]
            )
        else:
            break

    print(f"\nAgent > {run_res.text}\n")

if __name__ == "__main__":
    main()
