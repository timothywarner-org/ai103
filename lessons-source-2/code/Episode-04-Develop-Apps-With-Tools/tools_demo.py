"""
AI-103 Episode 4: Built-in Tools & Custom Function Calling
Demonstrates Code Interpreter and multi-turn function calling loops.
"""

import json
import os
import sys
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

load_dotenv()

# Mock Local Database / Business Logic
FLIGHT_DB = {
    "CP-104": {"origin": "Seattle", "destination": "New York", "status": "On Time", "gate": "B12", "baggage_claim": "4"},
    "CP-208": {"origin": "London", "destination": "Chicago", "status": "Delayed 45m", "gate": "D4", "baggage_claim": "7"}
}

def query_flight_status(flight_number: str) -> dict:
    flight_number = flight_number.upper().strip()
    return FLIGHT_DB.get(flight_number, {"error": f"Flight {flight_number} not found in schedule."})

def main() -> None:
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4.1")

    if not endpoint:
        print("[ERROR] AZURE_OPENAI_ENDPOINT is not set in .env")
        sys.exit(1)

    print("=" * 65)
    print("  AI-103 Episode 4: Code Interpreter & Custom Function Calling")
    print("=" * 65)

    token_provider = get_bearer_token_provider(
        DefaultAzureCredential(), "https://cognitiveservices.azure.com/.default"
    )
    client = OpenAI(base_url=endpoint, azure_ad_token_provider=token_provider)

    # ========================================================
    # PART 1: CODE INTERPRETER TOOL
    # ========================================================
    print("\n--- Part 1: Sandboxed Code Interpreter ---")
    calc_prompt = "Calculate the standard deviation of these quarterly revenue values in millions: [12.4, 15.1, 14.8, 18.2, 19.5, 22.0]."
    print(f"Prompt: {calc_prompt}")

    try:
        response_code = client.responses.create(
            model=deployment_name,
            instructions="You are a precise data analyst. Always use code interpreter for calculations.",
            input=calc_prompt,
            tools=[{"type": "code_interpreter"}]
        )
        print(f"Agent Output:\n{response_code.output_text}\n")
    except Exception as exc:
        print(f"Code Interpreter test failed: {exc}")

    # ========================================================
    # PART 2: CUSTOM FUNCTION CALLING DISPATCH LOOP
    # ========================================================
    print("--- Part 2: Custom Function Calling Switchboard Loop ---")

    # Tool Schema Definition
    flight_tool_schema = {
        "type": "function",
        "function": {
            "name": "query_flight_status",
            "description": "Queries real-time flight gate, status, and baggage carousel information by flight number.",
            "parameters": {
                "type": "object",
                "properties": {
                    "flight_number": {
                        "type": "string",
                        "description": "The airline flight code, e.g. CP-104 or CP-208"
                    }
                },
                "required": ["flight_number"]
            }
        }
    }

    user_query = "Can you tell me if flight CP-104 is on time and which baggage claim it will arrive at?"
    print(f"User > {user_query}")

    messages = [
        {"role": "system", "content": "You are Contoso Airport Concierge. Answer passenger flight inquiries using available tools."},
        {"role": "user", "content": user_query}
    ]

    # Initial inference pass
    call_response = client.chat.completions.create(
        model=deployment_name,
        messages=messages,
        tools=[flight_tool_schema],
        tool_choice="auto"
    )

    response_message = call_response.choices[0].message
    tool_calls = response_message.tool_calls

    if tool_calls:
        # Append assistant's tool invocation request to history
        messages.append(response_message)

        for tool_call in tool_calls:
            func_name = tool_call.function.name
            args = json.loads(tool_call.function.arguments)
            print(f"\n[Switchboard Intercept]: Model requested execution of '{func_name}' with args {args}")

            # Local execution
            if func_name == "query_flight_status":
                function_result = query_flight_status(args.get("flight_number", ""))
            else:
                function_result = {"error": "Unknown function"}

            print(f"[Local Execution Output]: {function_result}")

            # Append function response to history
            messages.append({
                "tool_call_id": tool_call.id,
                "role": "tool",
                "name": func_name,
                "content": json.dumps(function_result)
            })

        # Final synthesis pass
        final_response = client.chat.completions.create(
            model=deployment_name,
            messages=messages
        )
        print(f"\nAgent > {final_response.choices[0].message.content}\n")
    else:
        print(f"\nAgent > {response_message.content}\n")

if __name__ == "__main__":
    main()
