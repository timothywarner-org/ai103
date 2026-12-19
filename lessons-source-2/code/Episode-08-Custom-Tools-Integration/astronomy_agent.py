"""
AI-103 Episode 8: Custom Tools & Multi-Tool Parallel Dispatch Loop
Demonstrates FunctionTool schemas and handling parallel tool call executions.
"""

import json
import os
import sys
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import FunctionTool

load_dotenv()

# --- Local Domain Implementations ---
def local_next_visible_event(location: str) -> dict:
    loc = location.lower()
    if "south america" in loc or "chile" in loc:
        return {"event": "Total Solar Eclipse over Atacama Desert", "date": "2026-10-12", "visibility": "Peak"}
    return {"event": "Perseid Meteor Shower", "date": "2026-08-12", "visibility": "Moderate"}

def local_calculate_observation_cost(telescope: str, hours: int, priority: str) -> dict:
    rates = {"standard": 100, "advanced": 250, "premium": 500}
    base_rate = rates.get(telescope.lower(), 150)
    multiplier = 1.5 if priority.lower() == "urgent" else 1.0
    total = base_rate * hours * multiplier
    return {"telescope": telescope, "hours": hours, "priority": priority, "total_cost_usd": total}

def local_generate_observation_report(observer: str, location: str, event: str, cost: float) -> dict:
    report_content = (
        f"====================================================\n"
        f"     BELLOWS OBSERVATORY BOOKING CONFIRMATION\n"
        f"====================================================\n"
        f"Client Institution: {observer}\n"
        f"Observation Site:   {location}\n"
        f"Target Event:       {event}\n"
        f"Calculated Cost:    ${cost:,.2f} USD\n"
        f"Status:             CONFIRMED & SCHEDULED\n"
        f"====================================================\n"
    )
    file_name = "booking_report.txt"
    with open(file_name, "w") as f:
        f.write(report_content)
    return {"status": "success", "file_saved": file_name, "message": "Report written to disk."}

def main() -> None:
    endpoint = os.getenv("AZURE_AI_PROJECT_ENDPOINT")
    deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4.1")

    if not endpoint:
        print("[ERROR] AZURE_AI_PROJECT_ENDPOINT is not set in .env")
        sys.exit(1)

    print("=" * 65)
    print("  AI-103 Episode 8: Custom Function Tools & Parallel Dispatch Loop")
    print("=" * 65)

    client = AIProjectClient(endpoint=endpoint, credential=DefaultAzureCredential())

    # 1. Define Function Tools Schemas
    tool_event = FunctionTool({
        "name": "next_visible_event",
        "description": "Finds upcoming celestial events visible from a geographic location.",
        "parameters": {
            "type": "object",
            "properties": {"location": {"type": "string"}},
            "required": ["location"]
        }
    })

    tool_cost = FunctionTool({
        "name": "calculate_observation_cost",
        "description": "Calculates telescope observation rental fee.",
        "parameters": {
            "type": "object",
            "properties": {
                "telescope": {"type": "string", "enum": ["standard", "advanced", "premium"]},
                "hours": {"type": "integer"},
                "priority": {"type": "string", "enum": ["normal", "urgent"]}
            },
            "required": ["telescope", "hours", "priority"]
        }
    })

    tool_report = FunctionTool({
        "name": "generate_observation_report",
        "description": "Generates and writes an official booking report file to local disk.",
        "parameters": {
            "type": "object",
            "properties": {
                "observer": {"type": "string"},
                "location": {"type": "string"},
                "event": {"type": "string"},
                "cost": {"type": "number"}
            },
            "required": ["observer", "location", "event", "cost"]
        }
    })

    # 2. Create Temporary Agent
    print("Registering Astronomy Agent with 3 custom FunctionTools...")
    agent = client.agents.create(
        name="Astronomy Agent",
        model=deployment_name,
        instructions="You are Bellows College observatory coordinator. Use registered tools to query events, calculate costs, and write reports.",
        tools=[tool_event, tool_cost, tool_report]
    )

    conversation = client.agents.create_conversation()

    # 3. Parallel Tool Call Query
    user_query = "What is the next visible event from South America, and what is the cost for 5 hours premium telescope time at normal priority?"
    print(f"\nUser > {user_query}")

    run_res = client.agents.create_and_run_conversation(
        conversation_id=conversation.id,
        agent_id=agent.id,
        content=user_query
    )

    # 4. Dispatch Loop
    while run_res.status == "requires_action":
        tool_outputs = []
        for call in run_res.required_action.submit_tool_outputs.tool_calls:
            fname = call.function.name
            args = json.loads(call.function.arguments)
            print(f" -> [Switchboard Dispatch]: '{fname}' with {args}")

            if fname == "next_visible_event":
                out = local_next_visible_event(args["location"])
            elif fname == "calculate_observation_cost":
                out = local_calculate_observation_cost(args["telescope"], args["hours"], args["priority"])
            elif fname == "generate_observation_report":
                out = local_generate_observation_report(args["observer"], args["location"], args["event"], args["cost"])
            else:
                out = {"error": "unknown tool"}

            tool_outputs.append({"tool_call_id": call.id, "output": json.dumps(out)})

        run_res = client.agents.submit_tool_outputs(
            conversation_id=conversation.id,
            run_id=run_res.id,
            tool_outputs=tool_outputs
        )

    print(f"\nAgent > {run_res.text}\n")

if __name__ == "__main__":
    main()
