# AI-103 Episode 12: Build Agent-Driven Workflows Using Microsoft Foundry

> **Measurable Learning Objective:** By the end of this guide, you will be able to distinguish probabilistic model reasoning from deterministic workflow orchestration, construct declarative directed graphs in Microsoft Foundry using Executors and Edges, enforce structured JSON schema outputs on agent nodes, implement conditional branching and `For-Each` iteration loops, and invoke server-side workflows programmatically via the `azure-ai-projects` Python SDK.

---

## 1. Architectural Motivation: Decoupling Logic from Prompts

* **The Prompt Overloading Anti-Pattern:**
  * Engineering teams frequently attempt to encode complex conditional logic directly into LLM system instructions:
    ```text
    "If the ticket is technical, call tool A. Unless it mentions invoices, then call tool B, but if the customer is angry, route to C. You MUST ALWAYS follow this rule."
    ```
  * **Failure Mechanism:** Foundational models are probabilistic autoregressive predictors, not deterministic logic engines. As condition trees deepen, models suffer from instruction drift, rule precedence violations, and unpredictable state transitions.
* **The Workflow Solution:**
  * Decouple deterministic control flow (`if/else`, loops, switches, human approval gates) from non-deterministic reasoning (sentiment analysis, intent classification, text synthesis).
  * Microsoft Foundry Workflows provide a declarative visual canvas and execution engine for coordinating multiple specialized agents.

---

## 2. Core Graph Primitives: Executors, Edges, and Events

A Foundry workflow is a directed acyclic graph (DAG) comprised of three foundational components:

```
+---------------------------------------------------------------------------------+
|                       FOUNDRY WORKFLOW GRAPH PRIMITIVES                         |
+---------------------------------------------------------------------------------+
|  PRIMITIVE    | FUNCTIONAL DEFINITION          | ENGINE IMPLEMENTATIONS         |
+---------------+--------------------------------+--------------------------------+
|  1. Executors | Discrete execution units that  | - Set Variable                 |
|     (Nodes)   | consume input, execute logic,  | - For-Each Loop                |
|               | and emit typed output payloads | - Agent Node (LLM Inference)   |
|               |                                | - Deliver Message              |
+---------------+--------------------------------+--------------------------------+
|  2. Edges     | Directed pathways that route   | - Direct (Unconditional)       |
|               | execution tokens between nodes | - Conditional Predicate (If)   |
|               |                                | - Switch / Multi-Branch        |
|               |                                | - Fan-Out / Fan-In (Parallel)  |
+---------------+--------------------------------+--------------------------------+
|  3. Events    | Telemetry signals emitted      | - workflow_started             |
|               | during graph execution         | - node_output_created          |
|               |                                | - workflow_completed / error   |
+---------------------------------------------------------------------------------+
```

---

## 3. Foundational Multi-Agent Workflow Patterns

```
                          COMMON ORCHESTRATION PATTERNS
                                        |
         +------------------------------+------------------------------+
         |                                                             |
         v                                                             v
[ SEQUENTIAL PIPELINE ]                                      [ HUMAN-IN-THE-LOOP (HITL) ]
  [Ingest] -> [Agent 1: Draft] -> [Agent 2: Review]            [Agent: Propose Plan] -> [Human Gate]
  -> [Agent 3: Format] -> [Publish]                            -> [Approve? Yes/No Branching]

                                        |
         +------------------------------+------------------------------+
         |                                                             |
         v                                                             v
[ FAN-OUT / FAN-IN ]                                         [ ROUTER / TRIAGE DISPATCH ]
  [Batch Array] -> [Parallel Workers: A, B, C]                 [Triage Agent] -> [JSON Schema Category]
  -> [Aggregate Node: Consolidated Report]                     -> [Route: Billing | Tech | General]
```

---

## 4. Structured Output Enforcement (JSON Schema)

Deterministic downstream routing requires strict, machine-readable agent outputs. Rather than parsing probabilistic natural language, agent nodes can enforce strict JSON Schema contracts:

```json
{
  "type": "object",
  "properties": {
    "customer_issue": { "type": "string" },
    "category": {
      "type": "string",
      "enum": ["Billing", "Technical", "General"]
    },
    "confidence": {
      "type": "number",
      "minimum": 0.0,
      "maximum": 1.0
    }
  },
  "required": ["customer_issue", "category", "confidence"],
  "additionalProperties": false
}
```

---

## 5. Walkthrough: Contoso Pay Customer Support Triage Workflow

```
+---------------------------------------------------------------------------------------+
|  START NODE: Receives payload or initializes run                                      |
+---------------------------------------------------------------------------------------+
                                           |
                                           v
+---------------------------------------------------------------------------------------+
|  SET VARIABLE NODE: Local.SupportTickets (Array of 3 unclassified customer issues)    |
+---------------------------------------------------------------------------------------+
                                           |
                                           v
+---------------------------------------------------------------------------------------+
|  FOR-EACH LOOP: Iterates through each ticket as Local.CurrentTicket                   |
|                                                                                       |
|  +---------------------------------------------------------------------------------+  |
|  | AGENT NODE: Triage Agent (Classifies issue via strict JSON Schema)              |  |
|  +---------------------------------------------------------------------------------+  |
|                                          |                                            |
|                                          v                                            |
|  +---------------------------------------------------------------------------------+  |
|  | CONDITIONAL EDGE: Local.TriageOutputJSON.confidence > 0.6 ?                     |  |
|  +---------------------------------------------------------------------------------+  |
|                  |                                               |                    |
|             YES  v                                          NO   v                    |
|  +---------------------------------------+   +-------------------------------------+  |
|  | CONDITIONAL: category == "Billing"?   |   | DELIVER MESSAGE: Insufficient data; |  |
|  +---------------------------------------+   | request ticket clarification        |  |
|         |                     |              +-------------------------------------+  |
|     YES v                  NO v                                                       |
|  +------------------+  +------------------+                                           |
|  | ESCALATE TO      |  | AGENT NODE:      |                                           |
|  | HUMAN FINANCIAL  |  | Resolution Agent |                                           |
|  | SUPPORT TEAM     |  | (Drafts answer)  |                                           |
|  +------------------+  +------------------+                                           |
+---------------------------------------------------------------------------------------+
```

---

## 6. Programmatic Invocation with Python SDK

Workflows authored in the Foundry visual portal are published as server-side execution assets callable via the standard SDK:

```python
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

# 1. Initialize Project Client
project_client = AIProjectClient(
    endpoint=os.environ["AZURE_AI_PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential()
)

openai_client = project_client.get_openai_client()

# 2. Create Server-Side Conversation Thread
conversation = openai_client.conversations.create()

# 3. Invoke Server-Side Workflow by Name
response = openai_client.responses.create(
    conversation=conversation.id,
    extra_body={
        "agent_reference": {
            "type": "workflow",
            "name": "Contoso Pay customer support triage"
        },
        "input": "Start"
    },
    stream=False
)

# 4. Parse Synthesized Output
print(f"Workflow Result:\n{response.output_text}")

# 5. Clean up Conversation State
openai_client.conversations.delete(conversation.id)
```

---

## 7. Summary & Verification Checklist

### 7.1 Key Takeaways

* **Architectural Separation:** Never force probabilistic foundational models to act as deterministic rule engines; use Foundry Workflows to govern control flow.
* **Graph Composition:** Workflows connect **Executors** (Agent nodes, variable setters, loops) via **Edges** (direct, conditional predicates, switches).
* **Strict Schema Binding:** Bind explicit JSON schemas to agent nodes so downstream conditional edges can reliably evaluate typed properties (e.g., `category == "Billing"`).
* **Server-Side Encapsulation:** Complex multi-agent DAGs are hosted entirely within Foundry and invoked cleanly from client applications with minimal boilerplate code.

### 7.2 Practical Verification Checklist

| Status | Verification Step | Expected Outcome |
| :---: | :--- | :--- |
| [ ] | Workflow Canvas Setup | Workflow initialized in portal with designated variable containers. |
| [ ] | JSON Schema Attachment | Triage agent configured with required fields (`category`, `confidence`). |
| [ ] | For-Each Iteration | Workflow successfully iterates across all elements in input ticket array. |
| [ ] | Conditional Routing | High-confidence billing issues route to human escalation; tech issues route to Resolution Agent. |
| [ ] | Low-Confidence Fallback | Ambiguous prompts below confidence threshold (0.6) trigger clarification branch. |
| [ ] | SDK Invocation Test | Python script executes workflow via `extra_body.agent_reference` and prints parsed results. |
