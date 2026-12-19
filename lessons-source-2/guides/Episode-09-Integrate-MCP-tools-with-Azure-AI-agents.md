# AI-103 Episode 9: Integrate MCP Tools with Azure AI Agents

> **Measurable Learning Objective:** By the end of this guide, you will be able to explain the architecture of the Model Context Protocol (MCP), contrast manual tool integration with protocol-driven tool discovery, configure both remote URL-based and local FastMCP servers, bind MCP tools to Azure AI Foundry agents, and enforce Human-in-the-Loop (HITL) execution approval workflows using `MCPApprovalResponse`.

---

## 1. Architectural Motivation: The Tool Proliferation Bottleneck

* **The Ad-Hoc Tooling Deficit:** In classical custom function calling, every tool requires:
  * Hand-crafted JSON schemas declaring names, semantic descriptions, parameter data types, and required fields.
  * Custom client switchboard dispatcher code to intercept model tool calls and route arguments.
* **The Scaling Cliff:** While manageable for 2–3 functions, scaling to 20, 50, or 100 enterprise tools results in massive codebase bloat, maintenance overhead, and tight coupling between agent runtimes and local implementations.
* **The Model Context Protocol (MCP) Solution:**
  * Created by Anthropic and adopted across the enterprise AI ecosystem, MCP provides a universal, vendor-agnostic protocol for tool discovery and execution.
  * Treats tools as dynamic, queryable network services rather than static in-memory client functions.

---

## 2. MCP Client-Server Core Mechanics

```
+------------------+         1. Establish Session / Handshake         +------------------+
|    MCP CLIENT    | -----------------------------------------------> |    MCP SERVER    |
| (Foundry Agent / |                                                  | (Remote Web Host |
|  App Runtime)    | <----------------------------------------------- |  or Local Daemon)|
+------------------+                 2. Session ACK                   +------------------+
         |                                                                      |
         |                   3. list_tools() Request                            |
         | -------------------------------------------------------------------> |
         |                                                                      |
         |                   4. Return Tool Catalog & Parameter Schemas         |
         | <------------------------------------------------------------------- |
         |                                                                      |
         |                   5. Call Tool (Tool Name + Arguments)               |
         | -------------------------------------------------------------------> |
         |                                                                      |
         |                   6. Execute Function & Return Tool Result Payload   |
         | <------------------------------------------------------------------- |
```

* **MCP Server:** Hosts executable functions, maintains their parameter schemas, and exposes a standardized discovery endpoint (`list_tools`).
* **MCP Client:** Dynamically queries the server's tool catalog, injects available tools into the agent's context window, and orchestrates tool execution requests.

---

## 3. Deployment Topologies: Remote vs. Local MCP Servers

Microsoft Foundry agents interact with MCP servers across two primary architectural topologies:

```
+---------------------------------------------------------------------------------+
|                         MCP DEPLOYMENT TOPOLOGIES                               |
+---------------------------------------------------------------------------------+
|  TOPOLOGY           | HOSTING ENVIRONMENT           | AGENT ACCESS MECHANISM    |
+---------------------+-------------------------------+---------------------------+
|  Remote MCP Server  | Cloud HTTP Service            | Direct URL binding in     |
|                     | (e.g., Microsoft Learn Docs)  | `MCPTool(url="https://...")`|
+---------------------+-------------------------------+---------------------------+
|  Local MCP Server   | Client Local Machine          | Client spawns subprocess, |
|  (FastMCP)          | (Subprocess / stdio / SSE)    | runs `list_tools()`, maps |
|                     |                               | to Foundry `FunctionTool` |
+---------------------------------------------------------------------------------+
```

```
                          REMOTE VS. LOCAL MCP ARCHITECTURE
                                          |
         +--------------------------------+--------------------------------+
         |                                                                 |
         v                                                                 v
[ REMOTE CLOUD MCP SERVER ]                                    [ LOCAL SUBPROCESS MCP SERVER ]
  - Hosted at public/VNet HTTPS URL                              - FastMCP Python daemon on client host
  - Foundry cloud gateway directly invokes server                - Cloud agent cannot reach local machine
  - Requires zero client-side dispatch glue                      - Local client bridges calls via FunctionTool
```

---

## 4. Human-In-The-Loop (HITL) Governance & Approval Workflow

* **The Security Principle:** In enterprise environments, agents must not execute external actions or query sensitive endpoints autonomously without human oversight ("No YOLO Mode").
* **The Approval Handshake:**
  1. Agent evaluates instructions and determines an MCP tool call is required.
  2. Because `require_approval=True` is configured, the Foundry runtime halts execution and emits an `mcp_approval_request`.
  3. The client application inspects the tool name, description, and proposed parameter payload.
  4. The client (or human operator) verifies safety and returns an `MCPApprovalResponse(approved=True, item_id=request.id)`.
  5. The agent resumes execution and initiates the MCP invocation.

---

## 5. Implementation Walkthrough

### 5.1 Pattern 1: Remote MCP Server Integration (`MCPTool`)

```python
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPTool, MCPApprovalResponse

# 1. Initialize Foundry Project Client
project_client = AIProjectClient(
    endpoint=os.environ["AZURE_AI_PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential()
)

# 2. Register Remote MCP Tool with Strict Approval Requirement
mcp_tool = MCPTool(
    name="api_specs",
    url="https://learn.microsoft.com/api/mcp",
    require_approval=True
)

# 3. Create Agent with Bound MCP Tool
agent = project_client.agents.create(
    name="Azure Documentation Agent",
    model="gpt-4.1",
    instructions="You are an Azure infrastructure expert. Query Microsoft Learn MCP tools for CLI commands.",
    tools=[mcp_tool]
)

# 4. Threaded Conversation Loop with Approval Interception
conversation = project_client.agents.create_conversation()
prompt = "Give me the Azure CLI commands to create a Container App with managed identity."

response = project_client.agents.create_and_run_conversation(
    conversation_id=conversation.id,
    agent_id=agent.id,
    content=prompt
)

# 5. Handle Approval Handshake
if response.status == "requires_action" and response.required_action.type == "mcp_approval_request":
    request_id = response.required_action.mcp_approval_request.id
    target_tool = response.required_action.mcp_approval_request.tool_name

    print(f"[HITL Intercept] Agent requests permission to invoke tool: {target_tool}")

    # Authorize execution
    approval_response = MCPApprovalResponse(approved=True, item_id=request_id)

    response = project_client.agents.submit_mcp_approval(
        conversation_id=conversation.id,
        run_id=response.id,
        approvals=[approval_response]
    )

print(f"Agent > {response.text}")
```

### 5.2 Pattern 2: Building a Local Server with FastMCP

```python
# inventory_server.py
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("EnterpriseInventoryServer")

@mcp.tool()
def get_inventory_levels() -> dict:
    """Returns current warehouse stock levels across all active product SKUs."""
    return {
        "moisturizer": 6,
        "shampoo": 8,
        "skin_serum": 9,
        "body_spray": 140,
        "facial_cleanser": 125
    }

@mcp.tool()
def get_weekly_sales_stats() -> dict:
    """Returns 7-day trailing sales velocity per product SKU."""
    return {
        "moisturizer": 24,
        "shampoo": 30,
        "skin_serum": 28,
        "body_spray": 3,
        "facial_cleanser": 4
    }

if __name__ == "__main__":
    mcp.run()
```

---

## 6. Summary & Verification Checklist

### 6.1 Key Takeaways

* **Standardized Protocol:** MCP replaces brittle custom JSON tool schemas with dynamic protocol discovery (`list_tools`).
* **Protocol Decoupling:** Tool servers maintain their own dependencies, runtime logic, and documentation, cleanly decoupled from the consuming agent.
* **Remote Gateway Access:** Foundry agents natively query cloud-hosted MCP servers over HTTPS without client proxy code.
* **HITL Safety:** Enforce `require_approval=True` on all enterprise MCP tools to prevent unauthorized autonomous actions on production data.

### 6.2 Practical Verification Checklist

| Status | Verification Step | Expected Outcome |
| :---: | :--- | :--- |
| [ ] | Connect Remote MCP Tool | `MCPTool(name=..., url=..., require_approval=True)` successfully bound to agent definition. |
| [ ] | Intercept Approval Request | Application halts and detects `response.required_action.type == "mcp_approval_request"`. |
| [ ] | Submit Approval Token | `project_client.agents.submit_mcp_approval()` resumes run with `approved=True`. |
| [ ] | FastMCP Server Initialization | Local Python daemon starts without syntax errors using `@mcp.tool()` decorators. |
| [ ] | Protocol Tool Discovery | Client session executes `session.list_tools()` and receives JSON schema array. |
| [ ] | Reasoning Over Multi-Tool Output | Agent compares inventory against weekly sales to correctly recommend clearance and restock items. |
