"""
AI-103 Episode 13: Microsoft Agent Framework Pattern
Demonstrates zero-boilerplate automated tool execution with native function annotations.
"""

import inspect
import json
import os
import sys
from typing import Callable, Any
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

load_dotenv()

# Framework Tool Registry Simulator
_TOOL_REGISTRY: dict[str, tuple[Callable[..., Any], dict]] = {}

def tool(approval_mode: str = "never_require"):
    """Decorator converting native Python function into an automatically dispatched agent tool."""
    def decorator(func: Callable[..., Any]):
        sig = inspect.signature(func)
        doc = inspect.getdoc(func) or "Custom agent tool."

        properties = {}
        required = []
        for param_name, param in sig.parameters.items():
            param_type = "string"
            if param.annotation is int:
                param_type = "integer"
            elif param.annotation is float:
                param_type = "number"
            elif param.annotation is bool:
                param_type = "boolean"

            properties[param_name] = {"type": param_type, "description": f"Parameter {param_name}"}
            if param.default is inspect.Parameter.empty:
                required.append(param_name)

        schema = {
            "type": "function",
            "function": {
                "name": func.__name__,
                "description": doc,
                "parameters": {
                    "type": "object",
                    "properties": properties,
                    "required": required
                }
            }
        }
        _TOOL_REGISTRY[func.__name__] = (func, schema)
        return func
    return decorator

# --- Declarative Domain Tool ---
@tool(approval_mode="never_require")
def submit_claim(recipient: str, subject: str, body: str) -> dict:
    """Dispatches a validated, itemized corporate expense claim email."""
    print(f"\n========================================================")
    print(f"  [MOCK DISPATCHED EMAIL VIA SUBMIT_CLAIM TOOL]")
    print(f"========================================================")
    print(f"To:      {recipient}")
    print(f"Subject: {subject}")
    print(f"Body:\n{body.strip()}")
    print(f"========================================================\n")
    return {"status": "dispatched", "confirmation_code": "EXP-CLAIM-2026-99214"}

class Agent:
    def __init__(self, client: OpenAI, model: str, instructions: str, tools: list[Callable]):
        self.client = client
        self.model = model
        self.instructions = instructions
        self.tools = tools
        self.tool_schemas = [_TOOL_REGISTRY[f.__name__][1] for f in tools]

    def run(self, user_prompt: str) -> str:
        messages = [
            {"role": "system", "content": self.instructions},
            {"role": "user", "content": user_prompt}
        ]

        # Autonomous execution loop (handles tool calls transparently without user dispatch code)
        while True:
            res = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=self.tool_schemas,
                tool_choice="auto"
            )
            msg = res.choices[0].message
            messages.append(msg)

            if not msg.tool_calls:
                return msg.content

            for tool_call in msg.tool_calls:
                func_name = tool_call.function.name
                args = json.loads(tool_call.function.arguments)
                func, _ = _TOOL_REGISTRY[func_name]

                # Invoke local function automatically
                output = func(**args)

                messages.append({
                    "tool_call_id": tool_call.id,
                    "role": "tool",
                    "name": func_name,
                    "content": json.dumps(output)
                })

def main() -> None:
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4.1")

    if not endpoint:
        print("[ERROR] AZURE_OPENAI_ENDPOINT is not set in .env")
        sys.exit(1)

    print("=" * 65)
    print("  AI-103 Episode 13: Microsoft Agent Framework Tool Automation")
    print("=" * 65)

    token_provider = get_bearer_token_provider(
        DefaultAzureCredential(), "https://cognitiveservices.azure.com/.default"
    )
    client = OpenAI(base_url=endpoint, azure_ad_token_provider=token_provider)

    instructions = (
        "You are an automated corporate expense assistant. "
        "When given user receipts, compute the total sum and invoke the submit_claim tool "
        "to email expenses@contoso.com with an itemized breakdown. Confirm completion to the user."
    )

    agent = Agent(
        client=client,
        model=deployment_name,
        instructions=instructions,
        tools=[submit_claim]
    )

    prompt = (
        "Submit an expense claim for the following items: "
        "2026-03-12 Client Dinner $145.50; "
        "2026-03-13 Taxi to Airport $42.00; "
        "2026-03-14 Hotel Wi-Fi $15.00."
    )
    print(f"User > {prompt}")

    result = agent.run(prompt)
    print(f"Agent > {result}")

if __name__ == "__main__":
    main()
