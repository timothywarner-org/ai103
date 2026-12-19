# AI-103 Episode 13: Develop an AI Agent with the Microsoft Agent Framework

> **Measurable Learning Objective:** By the end of this guide, you will be able to explain the convergence of Semantic Kernel and AutoGen into the Microsoft Agent Framework, configure pluggable model chat providers, declare automatic tool bindings using the `@tool` decorator to eliminate custom dispatch switchboard code, and manage conversational state using `AgentThread`.

---

## 1. Architectural Evolution: Unifying Semantic Kernel & AutoGen

Prior to the release of the **Microsoft Agent Framework**, developers were forced to compromise between two divergent Microsoft open-source runtimes:

```
+---------------------------------------------------------------------------------+
|                       HISTORICAL AGENT RUNTIME DILEMMA                          |
+---------------------------------------------------------------------------------+
|  FRAMEWORK          | HISTORICAL FOCUS              | ARCHITECTURAL LIMITATION  |
+---------------------+-------------------------------+---------------------------+
|  Semantic Kernel    | Enterprise enterprise-ready   | Complex multi-agent group |
|                     | plugins, memory, C#/Java      | coordination required     |
|                     | bindings, deterministic flow  | significant manual piping |
+---------------------+-------------------------------+---------------------------+
|  AutoGen            | Research-oriented, cutting-   | Lacked enterprise SLA,    |
|                     | edge multi-agent conversations| strict typing, and unified|
|                     | and emergent debate loops     | cloud infrastructure hooks|
+---------------------+-------------------------------+---------------------------+
```

```
                               THE UNIFICATION
                                      |
         +----------------------------+----------------------------+
         |                                                         |
         v                                                         v
[ SEMANTIC KERNEL (Enterprise) ]                           [ AUTOGEN (Multi-Agent) ]
         |                                                         |
         +----------------------------+----------------------------+
                                      |
                                      v
              +-----------------------------------------------+
              |           MICROSOFT AGENT FRAMEWORK           |
              | - Generally Available (GA) Enterprise Runtime |
              | - Standardized Multi-Provider Abstraction     |
              | - Zero-Boilerplate Automatic Tool Dispatch    |
              | - Unified Single- & Multi-Agent Orchestration |
              +-----------------------------------------------+
```

---

## 2. Framework Core Architecture

The Microsoft Agent Framework standardizes agent execution across four architectural layers:

```
+-----------------------------------------------------------------------+
|  1. AGENT ABSTRACTION (`Agent`)                                       |
|  - System instructions, role persona, and execution configuration    |
+-----------------------------------------------------------------------+
                                   |
                                   v
+-----------------------------------------------------------------------+
|  2. CHAT PROVIDER LAYER (`ChatClient` / `AzureOpenAIResponseClient`)  |
|  - Decouples agent logic from specific models                         |
|  - Swap between Azure OpenAI, local SLMs, Anthropic, or Foundry       |
+-----------------------------------------------------------------------+
                                   |
                                   v
+-----------------------------------------------------------------------+
|  3. AUTOMATED FUNCTION TOOL DISPATCH (`@tool`)                        |
|  - Eliminates manual client switchboards (`requires_action` loops)   |
|  - Auto-infers JSON schemas from native Python type hints             |
|  - Transparent execution interception and return value serialization  |
+-----------------------------------------------------------------------+
                                   |
                                   v
+-----------------------------------------------------------------------+
|  4. CONVERSATION STATE & MEMORY (`AgentThread`)                       |
|  - Managed conversation context and multi-turn message storage       |
+-----------------------------------------------------------------------+
```

---

## 3. Eliminating the Switchboard Dispatcher Anti-Pattern

In classical custom function calling (Episodes 8 & 9), developers were forced to write verbose, error-prone event loops:

```python
# Classical Custom Function Calling (Manual Boilerplate Loop):
while response.status == "requires_action":
    for tool_call in response.required_action.submit_tool_outputs.tool_calls:
        if tool_call.function.name == "my_func":
            result = local_my_func(**json.loads(tool_call.function.arguments))
            outputs.append({"tool_call_id": tool_call.id, "output": json.dumps(result)})
    response = client.submit_tool_outputs(...)
```

With the **Microsoft Agent Framework**, all dispatch wiring is completely eliminated:

```python
# Microsoft Agent Framework (Zero Boilerplate):
@tool(approval_mode="never_require")
def my_func(arg1: str, arg2: int) -> dict:
    """Clear docstring used by LLM for tool selection."""
    return {"status": "success"}

# Agent automatically calls my_func when reasoning dictates!
response = agent.run("Process task...")
```

---

## 4. Implementation Walkthrough: Expense Claim Submission Agent

```python
import os
from azure.identity import AzureCliCredential
from agent_framework import Agent, tool
from agent_framework.azure import AzureOpenAIResponseClient

# 1. Define Tool using Native Python Types & Decorator
@tool(approval_mode="never_require")
def submit_claim(recipient: str, subject: str, body: str) -> dict:
    """Dispatches a validated, itemized corporate expense claim email."""
    print(f"\n[MOCK EMAIL DISPATCHED]")
    print(f"To: {recipient}")
    print(f"Subject: {subject}")
    print(f"Body:\n{body}\n")
    return {"status": "dispatched", "confirmation_code": "EXP-99214"}

# 2. Configure Pluggable Model Provider Client
client = AzureOpenAIResponseClient(
    endpoint=os.environ["AZURE_AI_PROJECT_ENDPOINT"],
    deployment_name="gpt-4.1",
    credential=AzureCliCredential()
)

# 3. Instantiate Agent with Integrated Tools
agent = Agent(
    client=client,
    instructions=(
        "You are an automated expense claim assistant. "
        "When requested, parse user expense data, calculate total sum, "
        "and invoke submit_claim to email expenses@contoso.com with an itemized breakdown. "
        "Confirm completion to the user."
    ),
    tools=[submit_claim]
)

# 4. Execute Multi-Step Goal (Ingest, Calculate, Invoke Tool, Synthesize)
user_prompt = (
    "Submit an expense claim for the following receipt entries: "
    "2026-03-12 Client Dinner $145.50; "
    "2026-03-13 Taxi to Airport $42.00; "
    "2026-03-14 Hotel Wi-Fi $15.00."
)

result = agent.run(user_prompt)

# 5. Display Final Synthesized Confirmation
print(f"Agent > {result.text}")
```

---

## 5. Summary & Verification Checklist

### 5.1 Key Takeaways

* **Framework Convergence:** Microsoft Agent Framework is the GA unified successor to Semantic Kernel and AutoGen, combining enterprise readiness with advanced multi-agent capabilities.
* **Provider Portability:** Client code binds to provider abstractions (`ChatClient`), allowing underlying models and regional hosting backends to be swapped without refactoring agent logic.
* **Declarative `@tool` Decorator:** Function schemas, parameter typing, and execution dispatch loops are managed natively by the framework, eliminating hundreds of lines of boilerplate switchboard code.
* **Threaded State:** Conversational memory and history persistence are managed seamlessly via `AgentThread`.

### 5.2 Practical Verification Checklist

| Status | Verification Step | Expected Outcome |
| :---: | :--- | :--- |
| [ ] | Install Agent Framework | Python virtual environment contains `agent-framework` packages. |
| [ ] | Decorate Custom Function | Native function decorated with `@tool` and typed parameter annotations. |
| [ ] | Configure Model Provider | `AzureOpenAIResponseClient` authenticated cleanly via Entra ID credential. |
| [ ] | Bind Agent with Tools | `Agent` constructor initialized with instructions and tool array. |
| [ ] | Zero-Dispatch Run Execution | `agent.run()` successfully triggers tool and synthesizes answer without custom event loop. |
| [ ] | Inspect Execution Telemetry | Verification of automatic argument deserialization and return value routing. |
