# AI-103 Episode 10: Build Knowledge-Enhanced AI Agents with Foundry IQ

> **Measurable Learning Objective:** By the end of this guide, you will be able to evaluate the architectural capabilities of Foundry IQ, categorize enterprise knowledge sources across Indexed, Lake, and Real-Time topologies, configure Azure AI Search vector indexing over Azure Blob Storage, formulate strict retrieval instructions to eliminate ungrounded hallucinations, and integrate knowledge bases into agents using the `azure-ai-projects` Python SDK.

---

## 1. Enterprise Grounding at Scale

* **The Hallucination Vector:** Foundational models operate strictly over finite historical training data; without enterprise grounding, models fabricate policies, inventory availability, and compliance procedures.
* **The File Search Limit:** Basic file upload tools cannot scale to tens of thousands of corporate documents, cross-departmental access controls, or real-time document modifications.
* **Foundry IQ Architectural Role:**
  * Acts as Microsoft Foundry’s unified, managed knowledge platform.
  * Decouples knowledge base lifecycle from individual agent definitions: one Foundry IQ knowledge base can be attached across multiple agents and applications.
  * Automates document parsing, chunking, vector embedding, and hybrid semantic retrieval backed by **Azure AI Search**.

---

## 2. Taxonomy of Enterprise Data Sources

Foundry IQ abstracts corporate data into three primary retrieval categories:

```
+---------------------------------------------------------------------------------+
|                       FOUNDRY IQ DATA SOURCE TAXONOMY                           |
+---------------------------------------------------------------------------------+
|  CATEGORY          | UNDERLYING REPOSITORIES         | OPERATIONAL ADVANTAGE    |
+--------------------+---------------------------------+--------------------------+
|  1. Indexed        | Azure AI Search Vector Store,   | Sub-second semantic      |
|     Sources        | Pre-indexed SharePoint Libraries| retrieval over terabytes |
+--------------------+---------------------------------+--------------------------+
|  2. Lake & Blob    | Azure Blob Storage,             | Ingestion of dynamic     |
|     Storage        | Microsoft Fabric OneLake        | batch PDFs and exports   |
+--------------------+---------------------------------+--------------------------+
|  3. Real-Time      | SharePoint Remote Connectors,   | Zero-staleness queries   |
|     Connectors     | Live Enterprise Web APIs        | with native M365 RBAC    |
+---------------------------------------------------------------------------------+
```

```
                          FOUNDRY IQ INGESTION & RETRIEVAL
                                         |
         +-------------------------------+-------------------------------+
         |                                                               |
         v                                                               v
[ BATCH INGESTION & INDEXING ]                              [ QUERY-TIME AGENT RETRIEVAL ]
  - Azure Blob Storage (Catalog PDFs)                         - Agent receives user prompt
  - Vector Embedding Pipeline                                 - Queries Foundry IQ Index via Search
  - Azure AI Search Inverted & Vector Index                   - Augments context with citations
```

---

## 3. Strict Retrieval Instructions: The Anti-Hallucination Contract

Foundational models require explicit instruction constraints to prevent fallback to internal parametric assumptions:

```
+---------------------------------------------------------------------------------+
|                       MANDATORY RETRIEVAL INSTRUCTION PILLARS                   |
+---------------------------------------------------------------------------------+
|  1. Mandatory Search Trigger   | "You must ALWAYS search the knowledge base     |
|                                | before answering any user question."           |
+--------------------------------+------------------------------------------------+
|  2. Parametric Refusal Rule    | "You must NEVER formulate answers using your   |
|                                | pre-trained background knowledge."             |
+--------------------------------+------------------------------------------------+
|  3. Unambiguous Citation Policy| "Every answer must explicitly cite the source  |
|                                | document name from which facts were extracted."|
+--------------------------------+------------------------------------------------+
|  4. Graceful Fallback Policy   | "If the knowledge base does not contain the    |
|                                | answer, respond strictly: 'I do not have that  |
|                                | information in current records. Contact HR.'"  |
+---------------------------------------------------------------------------------+
```

---

## 4. Ingestion Walkthrough: Connecting Blob Storage to Azure AI Search

```
+------------------+         +------------------+         +-------------------+
| AZURE BLOB       | ------> | EMBEDDING MODEL  | ------> | AZURE AI SEARCH   |
| (PDFs / Docs)    |         | (text-embedding) |         | (Vector + Hybrid) |
+------------------+         +------------------+         +-------------------+
                                                                    |
                                                                    v
+------------------+         +------------------+         +-------------------+
| CLIENT APP       | <------ | FOUNDRY AGENT    | <------ | FOUNDRY IQ        |
| (Grounded Output)|         | (GPT-4.1 Engine) |         | KNOWLEDGE BASE    |
+------------------+         +------------------+         +-------------------+
```

### Step-by-Step Configuration:
1. **Provision Search Compute:** Create an **Azure AI Search** resource in the same resource group as the Foundry project.
2. **Provision Document Storage:** Create an **Azure Blob Storage** account and create a private container (e.g., `contoso-products`).
3. **Upload Enterprise Corpus:** Ingest product catalogs, pricing sheets, or HR policy manuals as PDFs.
4. **Define Knowledge Base in Foundry Portal:**
   * Navigate to **Build > Knowledge > Create Knowledge Base**.
   * Select **Azure Blob Storage** as the ingestion source.
   * Attach the Azure AI Search instance to host the vector index.
   * Select a deployed vectorization model (e.g., `text-embedding-3-small`).
5. **Attach to Agent:** Bind the newly provisioned knowledge base under the agent’s **Knowledge** settings in the Build canvas.

---

## 5. Implementation Walkthrough: Client Application with `azure-ai-projects`

```python
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPApprovalResponse

# 1. Initialize Project Client
project_client = AIProjectClient(
    endpoint=os.environ["AZURE_AI_PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential()
)

# 2. Retrieve Product Expert Agent
agent = project_client.agents.get(agent_name="Product Expert Agent")

# 3. Create Server-Side Conversation Thread
conversation = project_client.agents.create_conversation()

# 4. Submit Query Requiring Deep Knowledge Ingestion
prompt = "What weatherproof features do Contoso tents offer?"

response = project_client.agents.create_and_run_conversation(
    conversation_id=conversation.id,
    agent_id=agent.id,
    content=prompt
)

# 5. Handle Knowledge Ingestion Approval Handshake
while response.status == "requires_action":
    if response.required_action.type == "mcp_approval_request":
        tool_call = response.required_action.mcp_approval_request
        print(f"[Approval Intercept] Agent querying: {tool_call.tool_name}")

        # Approve knowledge base query execution
        approval = MCPApprovalResponse(approved=True, item_id=tool_call.id)
        response = project_client.agents.submit_mcp_approval(
            conversation_id=conversation.id,
            run_id=response.id,
            approvals=[approval]
        )

# 6. Display Grounded Output with Citations
print(f"Agent > {response.text}")
```

---

## 6. Summary & Verification Checklist

### 6.1 Key Takeaways

* **Decoupled Architecture:** Foundry IQ centralizes enterprise RAG into shared knowledge bases that serve multiple agents across a project.
* **Underlying Vector Search:** Azure AI Search provides the enterprise-grade indexing, chunking, and cosine similarity ranking beneath Foundry IQ.
* **Instructional Guardrails:** Always couple knowledge bases with strict system instructions that mandate citations and explicitly prohibit answering from parametric weights.
* **SharePoint Remote Integration:** Use SharePoint Remote data sources when real-time, zero-staleness access with native Microsoft 365 security permissions is required.

### 6.2 Practical Verification Checklist

| Status | Verification Step | Expected Outcome |
| :---: | :--- | :--- |
| [ ] | Provision AI Search | Azure AI Search instance active and connected to target Foundry resource. |
| [ ] | Blob Storage Ingestion | Enterprise PDF documents uploaded to dedicated Azure Blob container. |
| [ ] | Knowledge Base Indexing | Foundry IQ successfully chunks, embeds, and indexes blob documents into AI Search. |
| [ ] | Attach Knowledge to Agent | Knowledge base visible and enabled under agent definition. |
| [ ] | Anti-Hallucination Prompt | Instructions include mandatory search trigger and refusal fallback clause. |
| [ ] | End-to-End Execution | Client query returns grounded response containing accurate factual citations. |
