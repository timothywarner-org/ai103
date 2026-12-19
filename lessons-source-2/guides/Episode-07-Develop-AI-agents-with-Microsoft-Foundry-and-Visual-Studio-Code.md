# AI-103 Episode 7: Develop AI Agents with Microsoft Foundry and Visual Studio Code

> **Measurable Learning Objective:** By the end of this guide, you will be able to distinguish reactive chat applications from autonomous agents operating inside the "ambiguity loop," provision server-side agents in Microsoft Foundry, manage and test agents locally using Visual Studio Code and the Microsoft AI Toolkit, and interact with agents programmatically via the `azure-ai-projects` Python SDK.

---

## 1. Architectural Pivot: From Chat Apps to Autonomous Agents

```
+---------------------------------------------------------------------------------+
|                       CHAT APPLICATIONS VS. AUTONOMOUS AGENTS                   |
+---------------------------------------------------------------------------------+
|  DIMENSION          | CHAT APPLICATION              | AUTONOMOUS AGENT          |
+---------------------+-------------------------------+---------------------------+
|  Operational Role   | Reactive Informant            | Proactive Executor        |
|  Interaction Model  | Single-turn prompt-response   | Multi-step iterative loop |
|  Outcome            | Explains how to complete task | Executes task on behalf   |
|                     | (e.g., "Submit form HR-12")   | of user via backend APIs  |
|  Client Complexity  | Client wires models & tools   | High-level abstraction;   |
|                     | manually on every call        | server encapsulates state |
+---------------------------------------------------------------------------------+
```

### 1.1 The "Ambiguity Loop" (Agentic Loop)

```
                     +-----------------------------------+
                     |         AGENTIC GOAL DEFINED      |
                     +-----------------------------------+
                                       |
                                       v
+-------------------> +-----------------------------------+
|                     |   EVALUATE STATE & INSTRUCTIONS   |
|                     +-----------------------------------+
|                                       |
|                                       v
|                     +-----------------------------------+
|                     |   DETERMINE REQUIRED TOOL ACTION  |
|                     +-----------------------------------+
|                                       |
|                                       v
|                     +-----------------------------------+
|                     |   EXECUTE TOOL (API / Search /    |
|                     |   Code Interpreter Sandbox)       |
|                     +-----------------------------------+
|                                       |
|                                       v
|                     +-----------------------------------+
|       NO            |   IS OBJECTIVE SATISFIED?         |
+-------------------- |   (Synthesize & verify state)     |
                      +-----------------------------------+
                                       | YES
                                       v
                      +-----------------------------------+
                      |   RETURN FINAL ARTIFACT / OUTCOME |
                      +-----------------------------------+
```

* **Core Strength:** LLMs excel within this loop when requirements cannot be expressed as strict deterministic procedural code (`if A then B`). The agent deliberates over ambiguous returns, retries with alternate parameters, and converges on goal completion.
* **Prime Enterprise Candidates:**
  * Routine tasks requiring contextual judgment (e.g., triage of unformatted customer complaints).
  * High-volume analytical bottlenecks (e.g., parsing massive multi-gigabyte server telemetry logs).
  * Continuous 24/7 global operations without timezone constraints.

---

## 2. Microsoft Foundry Agent Service Architecture

In foundational chat architectures, the client application bears the burden of tracking conversation history, instantiating model deployments, and parsing tool call schemas. The **Foundry Agent Service** encapsulates these into a managed server-side entity:

```
+---------------------------------------------------------------------------------+
|                       CLIENT APPLICATION (Thin Consumer)                        |
|                       - Binds to: PROJECT_ENDPOINT + AGENT_NAME / AGENT_ID      |
+---------------------------------------------------------------------------------+
                                       |
                                       v
+---------------------------------------------------------------------------------+
|                       FOUNDRY AGENT RUNTIME (Server-Side)                       |
|  +---------------------------------------------------------------------------+  |
|  | AGENT DEFINITION: Role instructions, persona, operational constraints     |  |
|  +---------------------------------------------------------------------------+  |
|  | MODEL ATTACHMENT: Bound to foundational model (e.g., GPT-4.1)             |  |
|  +---------------------------------------------------------------------------+  |
|  | SERVER-SIDE CONVERSATION THREAD: Automatic history persistence            |  |
|  +---------------------------------------------------------------------------+  |
|  | MANAGED ATTACHED TOOLS:                                                   |  |
|  | - File Search (RAG Index over IT policy docs)                             |  |
|  | - Code Interpreter (Sandboxed Python container with CSV performance data) |  |
|  | - Enterprise Custom Function Tool Endpoints                               |  |
|  +---------------------------------------------------------------------------+  |
+---------------------------------------------------------------------------------+
```

---

## 3. Authoring Patterns: Portal Prototyping vs. Code-First Delivery

* **Portal Prototyping (`ai.azure.com`):**
  * Fast, visual assembly in the **Build > Agents** canvas.
  * Drag-and-drop attachment of policy documents (File Search vector stores) and CSV telemetry files (Code Interpreter).
  * Ideal for rapid prompt refinement and interactive testing before production code is written.
* **Code-First Delivery (`azure-ai-projects`):**
  * Fully declarative Python SDK definitions.
  * Allows agent instruction sets, tool schemas, and model bindings to be tracked in Git version control and submitted for formal peer review.

---

## 4. Implementation Walkthrough: IT Support Agent with VS Code & Python SDK

### 4.1 Local Development Environment Configuration

1. **Install Extensions:** Install the **Microsoft AI Toolkit** extension in Visual Studio Code.
2. **Authenticate & Discover:** Connect to the Azure subscription; the AI Toolkit displays deployed models and remote Foundry agents directly in the explorer panel.
3. **Environment Configuration (`.env`):**
   ```ini
   AZURE_AI_PROJECT_ENDPOINT="https://<foundry-resource-name>.<region>.api.azureml.ms"
   AZURE_AI_AGENT_NAME="IT Support Agent"
   ```

### 4.2 Programmatic Agent Execution (`azure-ai-projects`)

```python
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

# 1. Initialize Project Client with Entra ID
project_client = AIProjectClient(
    endpoint=os.environ["AZURE_AI_PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential()
)

# 2. Retrieve server-side agent definition by name
agent = project_client.agents.get(agent_name=os.environ["AZURE_AI_AGENT_NAME"])

# 3. Create managed server-side conversation thread
conversation = project_client.agents.create_conversation()

# 4. Submit prompt and execute agentic loop
user_prompt = "Analyze system performance data and generate a chart showing CPU spikes over 80%."

response = project_client.agents.create_and_run_conversation(
    conversation_id=conversation.id,
    agent_id=agent.id,
    content=user_prompt
)

# 5. Extract text synthesis and download generated artifacts
print(f"Agent > {response.text}")

for file_ref in response.file_references:
    file_content = project_client.agents.download_file(file_id=file_ref.file_id)
    with open(f"downloads/{file_ref.filename}", "wb") as f:
        f.write(file_content)
    print(f"[Artifact Saved] {file_ref.filename}")
```

---

## 5. Summary & Verification Checklist

### 5.1 Key Takeaways

* **The Agent Paradigm:** Autonomous agents move beyond answering questions to independently planning, executing tools, and evaluating outcomes across iterative loops.
* **High-Level Abstraction:** Foundry Agent Service isolates the client application from raw model inference, vector database lookups, and function dispatch logic.
* **Managed Conversation State:** Conversation threads are maintained server-side; clients track only the active `conversation.id`.
* **Multimodal Code Execution:** Sandboxed code interpreters generate deterministic analysis, mathematical statistics, and physical artifacts (e.g., matplotlib charts) downloadable via the SDK.

### 5.2 Practical Verification Checklist

| Status | Verification Step | Expected Outcome |
| :---: | :--- | :--- |
| [ ] | Provision Agent in Portal | Agent created in **Build > Agents** with attached File Search index and Code Interpreter. |
| [ ] | Discover in VS Code | Agent appears in **Microsoft AI Toolkit** tree and responds in local interactive test canvas. |
| [ ] | Ingest Project Endpoint | Environment variable configured with high-level Project URI (`*.api.azureml.ms`), not OpenAI URI. |
| [ ] | Authenticate via Entra ID | `AIProjectClient` instantiates cleanly using `DefaultAzureCredential`. |
| [ ] | Execute Threaded Run | Conversation created server-side; agent synthesizes grounded answer citing policy PDF. |
| [ ] | Download Generated Artifact | Code Interpreter executes Python script and client saves generated PNG chart locally. |
