# AI-103 Episode 16: Develop a Text Analysis Agent with the Azure Language MCP Server

> **Measurable Learning Objective:** By the end of this guide, you will be able to connect Microsoft Foundry agents to the native Azure Language Model Context Protocol (MCP) server, configure automated tool approval permissions, formulate agent system instructions to offload perception tasks to specialized micro-services, and inspect raw execution trace telemetry.

---

## 1. Architectural Convergence: Protocol Meets Purpose-Built NLP

```
+---------------------------------------------------------------------------------+
|                       ARCHITECTURAL EVOLUTION TOWARD MCP                        |
+---------------------------------------------------------------------------------+
|  EPISODE            | ARCHITECTURAL PATTERN          | LIMITATION               |
+---------------------+--------------------------------+--------------------------+
|  Episode 8          | Custom Python Function Calling | Manual JSON schema and   |
|                     |                                | switchboard dispatch code|
+---------------------+-------------------------------+--------------------------+
|  Episode 15         | Standalone TextAnalyticsClient | Code must manually invoke|
|                     | API calls                      | language methods outside |
|                     |                                | the agent's reason loop  |
+---------------------+-------------------------------+--------------------------+
|  Episode 16         | Native Azure Language          | Zero glue code; agent    |
|  (Current)          | MCP Server Tool                | autonomously discovers,  |
|                     |                                | invokes, and reasons over|
|                     |                                | language micro-services  |
+---------------------------------------------------------------------------------+
```

```
                          AGENT + LANGUAGE MCP TOPOLOGY
                                         |
[ USER PROMPT: "Scrub PII from invoice" ]
                   |
                   v
+-----------------------------------------------------------------------+
|  FOUNDRY AGENT (GPT-4.1 Frontier Reasoning Core)                      |
|  - Identifies PII extraction intent from prompt                       |
|  - Inspects MCP catalog and selects `recognize_pii_entities` tool     |
+-----------------------------------------------------------------------+
                   |
                   | Formats text payload via standardized MCP call
                   v
+-----------------------------------------------------------------------+
|  AZURE LANGUAGE MCP SERVER (Purpose-Built Cognitive Service)          |
|  - Executes deterministic, sub-second entity extraction & redaction   |
|  - Incurs zero generative token cost                                  |
+-----------------------------------------------------------------------+
                   |
                   | Returns structured entities & sanitized text payload
                   v
+-----------------------------------------------------------------------+
|  FINAL CLIENT SYNTHESIS                                               |
|  - Agent incorporates clean entities into natural language response   |
+-----------------------------------------------------------------------+
```

---

## 2. Configuring the Azure Language MCP Tool in Foundry Portal

1. **Access Agent Workspace:** In `ai.azure.com`, navigate to **Build > Agents** and select the target agent.
2. **Open Tool Catalog:** Click **Add Tool > Browse Catalog** and search for **Azure Language in Foundry tools**.
3. **Configure Resource Connection:**
   * **Tool Name:** `Azure Language in Foundry tools`
   * **Resource Target:** Enter the parent resource container name (e.g., `<resource-name>-resource`).
   * **Authentication:** Select Key or Entra ID Managed Identity.
4. **Configure Auto-Approval Policy:**
   * In production or interactive dev, MCP tools default to **Never auto-approve** (requiring explicit human confirmation).
   * For trusted read-only analytical micro-services, click **Configure Tool** and select **Auto-approve all tools** to enable non-blocking autonomous execution.
5. **System Instruction Optimization:**
   * Foundational models will attempt to guess PII and entities if not instructed otherwise.
   * Mandate tool usage in system instructions:
     ```text
     You are an AI agent that assists enterprise users with text analysis.
     You must ALWAYS call the Azure Language MCP tools to detect language,
     extract named entities, or redact PII. Never attempt to guess entities
     from pre-trained parametric weights.
     ```

---

## 3. Implementation Walkthrough: Programmatic Client Invocation

Because the Language MCP server is registered directly on the server-side agent definition within Foundry, client code remains exceptionally lightweight:

```python
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

# 1. Initialize Foundry Project Client
project_client = AIProjectClient(
    endpoint=os.environ["AZURE_AI_PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential()
)

openai_client = project_client.get_openai_client()

# 2. Ingest Document Requiring High-Precision Analysis
prompt = (
    "Extract all named entities and scrub sensitive PII from this incident report: "
    "'Pierre Dupont and I visited Contoso Headquarters in Paris on July 14th. "
    "Pierre was assigned employee badge ID EMP-88219 and can be reached at pierre@contoso.com.'"
)

# 3. Dispatch Query to Server-Side Agent
response = openai_client.responses.create(
    model="gpt-4.1",
    extra_body={
        "agent_reference": {
            "name": "Text Analysis Agent"
        }
    },
    input=prompt
)

# 4. Display Final Grounded Synthesis
print(f"Agent > {response.output_text}")
```

---

## 4. Diagnostic Execution Traces & Troubleshooting

When troubleshooting agent tool decisions, inspecting the raw JSON execution trace reveals the internal MCP protocol exchange:

```json
{
  "agent_id": "text-analysis-agent-v4",
  "model": "gpt-4.1",
  "mcp_discovery": [
    "detect_language",
    "recognize_entities",
    "recognize_pii_entities"
  ],
  "tool_calls": [
    {
      "tool_name": "recognize_entities",
      "status": "success",
      "extracted": {
        "persons": ["Pierre Dupont"],
        "organizations": ["Contoso Headquarters"],
        "locations": ["Paris"],
        "dates": ["July 14th"]
      }
    },
    {
      "tool_name": "recognize_pii_entities",
      "status": "success",
      "redacted_text": "[REDACTED] and I visited Contoso Headquarters in Paris on July 14th. Pierre was assigned employee badge ID [REDACTED] and can be reached at [REDACTED]."
    }
  ]
}
```

* **Common Failure Mode:** Client application halts indefinitely or throws an unhandled action exception.
  * **Root Cause:** The agent's MCP tool was set to manual approval, but the client code omitted the `submit_mcp_approval` event listener.
  * **Remediation:** Either implement the client approval polling loop or configure the tool for **Auto-approve** within the Foundry portal.

---

## 5. Summary & Verification Checklist

### 5.1 Key Takeaways

* **Standardized Micro-Service Bridge:** The Azure Language MCP server exposes production NLP capabilities to any agent without custom client-side switchboard code.
* **Economic & Performance Efficiency:** Offloading entity recognition and PII redaction to specialized micro-models slashes token costs and latency while eliminating non-deterministic hallucinations.
* **Tool Auto-Approval Governance:** Configure MCP approval modes deliberately: use manual HITL for destructive API actions and auto-approval for deterministic analytical tasks.
* **Prompt Disambiguation:** Explicitly instruct the agent to prioritize Language MCP tools over internal parametric language capabilities.

### 5.2 Practical Verification Checklist

| Status | Verification Step | Expected Outcome |
| :---: | :--- | :--- |
| [ ] | Attach Language MCP Tool | Tool configured in agent portal under **Tools > Azure Language**. |
| [ ] | Configure Approval Mode | Set to **Auto-approve** for non-blocking automated script execution. |
| [ ] | Validate System Instructions | System prompt explicitly directs text analysis requests to MCP tools. |
| [ ] | Execute NER Analysis | Agent correctly extracts typed Persons, Orgs, Locations, and Dates. |
| [ ] | Execute PII Redaction | Agent scrubs email addresses, badge IDs, and phone numbers. |
| [ ] | Audit Execution Logs | Diagnostic trace verifies model emitted tool calls directly to Language MCP server. |
