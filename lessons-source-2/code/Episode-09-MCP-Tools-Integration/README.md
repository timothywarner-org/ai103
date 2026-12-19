# Episode 09: Integrate MCP Tools with Azure AI Agents

## Overview
This module implements the **Model Context Protocol (MCP)** architecture with Microsoft Foundry:
1. **Local FastMCP Server (`inventory_mcp_server.py`)**: A Python MCP daemon exposing dynamic inventory stock and weekly sales velocity tools.
2. **Foundry MCP Client (`mcp_agent_client.py`)**: Connects to an MCP-enabled agent and executes the **Human-in-the-Loop (HITL)** approval handshake via `MCPApprovalResponse`.

---

## Setup & Configuration

1. Navigate to this directory:
   ```bash
   cd /Users/sev1pi/Downloads/transcripts/AI-103/code/Episode-09-MCP-Tools-Integration
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure `.env`:
   ```bash
   cp .env.example .env
   ```
   Set your target Project endpoint:
   ```ini
   AZURE_AI_PROJECT_ENDPOINT=https://<your-resource-name>.<region>.api.azureml.ms
   AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4.1
   ```

---

## Running the Code

### 1. Launch the Local FastMCP Server (Terminal 1)
```bash
python inventory_mcp_server.py
```

### 2. Run the Foundry MCP Agent Client (Terminal 2)
```bash
python mcp_agent_client.py
```

### Script Execution Sequence
- Queries agent: *"Compare current inventory against weekly sales to identify SKUs requiring immediate restocking."*
- Intercepts `mcp_approval_request` for tool invocation.
- Prompts operator to approve execution (`approved=True`).
- Agent synthesizes clearance recommendations based on returned stock velocity data.
