# AI-103 Episode 8: Integrate Custom Tools into Your Agent

> **Measurable Learning Objective:** By the end of this guide, you will be able to evaluate the four custom tool integration architectures in Microsoft Foundry (Client Function Calling, Azure Functions, OpenAPI 3.0 Specifications, and Azure Logic Apps), define parameter schemas using the `FunctionTool` class in the `azure-ai-projects` SDK, implement the multi-turn client dispatch switchboard loop, and handle multi-tool parallel calls.

---

## 1. Beyond Out-of-the-Box Tools

* **The Enterprise Integration Frontier:** Built-in tools (Web Search, File Search, Code Interpreter) satisfy generic search and calculation requirements, but cannot interact with proprietary enterprise systems:
  * Transactional inventory databases
  * Enterprise Service Management / Ticketing APIs (Jira, ServiceNow)
  * Proprietary pricing engines and ERP platforms (SAP, Salesforce)
* **The Custom Tool Mandate:** Custom tools convert the agent from an informative conversationalist into an authorized actor within internal business workflows.

---

## 2. Four Custom Tool Integration Architectures

Microsoft Foundry supports four distinct integration patterns based on where compute and execution logic reside:

```
+---------------------------------------------------------------------------------+
|                       CUSTOM TOOL INTEGRATION PATTERNS                          |
+---------------------------------------------------------------------------------+
|  INTEGRATION PATTERN   | EXECUTION VENUE     | COMPUTE LOCATION| USE CASE       |
+------------------------+---------------------+-----------------+----------------+
|  1. Client Function    | Client Application  | Local Machine / | Local file I/O,|
|     Calling            | Dispatch Loop       | App Host        | in-memory state|
+------------------------+---------------------+-----------------+----------------+
|  2. Azure Functions    | Direct HTTP Trigger | Serverless      | CPU-intensive, |
|                        | from Agent Gateway  | Cloud Compute   | async microjobs|
+------------------------+---------------------+-----------------+----------------+
|  3. OpenAPI 3.0        | REST API Endpoint   | Enterprise Web  | Standardized   |
|     (Swagger) Specs    | via HTTP Gateway    | Service Fleet   | microservices  |
+------------------------+---------------------+-----------------+----------------+
|  4. Azure Logic Apps   | Low-Code Workflow   | Managed Cloud   | Multi-SaaS     |
|                        | HTTP Webhook        | Integration     | orchestration  |
+---------------------------------------------------------------------------------+
```

```
                          AGENT TOOL INVOCATION TOPOLOGIES
                                         |
         +-------------------------------+-------------------------------+
         |                                                               |
         v                                                               v
[ CLIENT-SIDE DISPATCH ]                                    [ CLOUD-DIRECT ENDPOINTS ]
  - Agent returns `function_call` payload                      - Agent directly invokes REST URLs
  - Client acts as switchboard operator                        - OpenAPI 3.0 Swagger schemas
  - Local Python/C# executes & returns output                  - Azure Functions / Logic Apps
```

---

## 3. Client Function Calling: The Switchboard Operator Pattern

Because foundational models in cloud datacenters cannot reach into private on-premise networks or local client machines, client-side function execution operates via an asynchronous dispatch loop:

```
+---------------+                      +---------------+                      +---------------+
| CLIENT HOST   |                      | FOUNDRY AGENT |                      | LOCAL STORAGE |
+---------------+                      +---------------+                      +---------------+
        |                                      |                                      |
        | 1. Register Tool Definitions         |                                      |
        |    (Name, Description, Param Schema) |                                      |
        |------------------------------------->|                                      |
        |                                      |                                      |
        | 2. Submit User Prompt                |                                      |
        |------------------------------------->|                                      |
        |                                      | 3. Agent evaluates instructions and  |
        |                                      |    determines required functions     |
        |                                      |                                      |
        | 4. Returns `function_call` item(s)   |                                      |
        |<-------------------------------------|                                      |
        |                                                                             |
        | 5. Dispatch: Parse arguments & execute local Python function                |
        |---------------------------------------------------------------------------->|
        |                                                                             |
        | 6. Return deterministic local data / write file artifact                    |
        |<----------------------------------------------------------------------------|
        |                                      |                                      |
        | 7. Submit `function_call_output`     |                                      |
        |------------------------------------->|                                      |
        |                                      | 8. Synthesizes natural language      |
        |                                      |    response incorporating data       |
        | 9. Final Answer Received             |                                      |
        |<-------------------------------------|                                      |
```

---

## 4. Implementation Walkthrough: Astronomy Agent

### 4.1 Schema Registration with `FunctionTool`

```python
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import FunctionTool

# 1. Initialize Project Client
project_client = AIProjectClient(
    endpoint=os.environ["AZURE_AI_PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential()
)

# 2. Define Function Schemas
event_tool = FunctionTool({
    "name": "next_visible_event",
    "description": "Finds the next upcoming astronomical event visible from a geographic location.",
    "parameters": {
        "type": "object",
        "properties": {
            "location": {"type": "string", "description": "Target city, country, or continent"}
        },
        "required": ["location"]
    }
})

cost_tool = FunctionTool({
    "name": "calculate_observation_cost",
    "description": "Calculates rental cost for telescope observation time.",
    "parameters": {
        "type": "object",
        "properties": {
            "telescope": {"type": "string", "enum": ["standard", "advanced", "premium"]},
            "hours": {"type": "integer", "description": "Number of observation hours"},
            "priority": {"type": "string", "enum": ["normal", "urgent"]}
        },
        "required": ["telescope", "hours", "priority"]
    }
})

report_tool = FunctionTool({
    "name": "generate_observation_report",
    "description": "Generates and writes a formal observation booking report to disk.",
    "parameters": {
        "type": "object",
        "properties": {
            "observer": {"type": "string", "description": "Name of requesting institution"},
            "location": {"type": "string"},
            "event": {"type": "string"},
            "cost": {"type": "number"}
        },
        "required": ["observer", "location", "event", "cost"]
    }
})

# 3. Create Agent with Bound Tool Definitions
agent = project_client.agents.create(
    name="Astronomy Agent",
    model="gpt-4.1",
    instructions="You are an observatory coordinator assistant. Call tools to query events, calculate costs, and write reports.",
    tools=[event_tool, cost_tool, report_tool]
)
```

### 4.2 Multi-Tool Client Dispatch Loop

```python
# Create conversation
conversation = project_client.agents.create_conversation()

# User prompt requiring multiple parallel tools
prompt = "What is the next visible event from South America, and what is the cost for 5 hours premium telescope time at normal priority?"

response = project_client.agents.create_and_run_conversation(
    conversation_id=conversation.id,
    agent_id=agent.id,
    content=prompt
)

# Dispatch switchboard operator loop
while response.status == "requires_action":
    tool_outputs = []

    for tool_call in response.required_action.submit_tool_outputs.tool_calls:
        func_name = tool_call.function.name
        args = json.loads(tool_call.function.arguments)

        # Dispatch to local implementations
        if func_name == "next_visible_event":
            result = local_query_event(args["location"])
        elif func_name == "calculate_observation_cost":
            result = local_calculate_cost(args["telescope"], args["hours"], args["priority"])
        elif func_name == "generate_observation_report":
            result = local_write_report(args["observer"], args["location"], args["event"], args["cost"])
        else:
            result = {"error": "Unknown function"}

        tool_outputs.append({
            "tool_call_id": tool_call.id,
            "output": json.dumps(result)
        })

    # Submit tool execution results back to the agent runtime
    response = project_client.agents.submit_tool_outputs(
        conversation_id=conversation.id,
        run_id=response.id,
        tool_outputs=tool_outputs
    )

print(f"Agent > {response.text}")
```

---

## 5. Integrating Cloud Services: OpenAPI & Serverless Compute

* **OpenAPI 3.0 / Swagger Integration:**
  * Ingest existing enterprise REST APIs by binding OpenAPI 3.0 JSON/YAML manifests directly to the agent definition.
  * The agent reads path endpoints, query parameters, authentication headers, and schema contracts natively without custom client glue code.
* **Azure Functions:**
  * Move compute-intensive data parsing, cryptographic signing, or long-running tasks into cloud-hosted serverless functions triggered directly via HTTP.

---

## 6. Summary & Verification Checklist

### 6.1 Key Takeaways

* **Integration Scope:** Custom tools unlock proprietary enterprise databases, ticketing systems, and internal calculation engines.
* **Client Switchboard Model:** In client function calling, the cloud model emits a structured invocation request (`function_call`); the client validates arguments, executes local code, and submits output back to the agent.
* **Parallel Execution:** Advanced agents can request multiple distinct tool invocations in a single turn (e.g., querying event dates and calculating rental prices simultaneously).
* **Declarative API Ingestion:** For cloud-hosted microservices, provide OpenAPI 3.0 specifications to let the agent invoke endpoints directly without client dispatch code.

### 6.2 Practical Verification Checklist

| Status | Verification Step | Expected Outcome |
| :---: | :--- | :--- |
| [ ] | Author Tool Schemas | Every tool possesses an unambiguous semantic description and typed parameter schema. |
| [ ] | Bind Tools to Agent | `project_client.agents.create()` succeeds with custom `FunctionTool` objects attached. |
| [ ] | Intercept `requires_action` | Client dispatch loop identifies `response.status == "requires_action"`. |
| [ ] | Handle Parallel Calls | Switchboard loop iterates through multiple `tool_calls` in a single response. |
| [ ] | Submit Tool Outputs | Client packages JSON payloads with matching `tool_call_id` and submits via SDK. |
| [ ] | Final Synthesis Verification | Agent returns coherent natural language answer synthesizing outputs from all invoked tools. |
