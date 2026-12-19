# AI-103 Episode 14: Orchestrate a Multi-Agent Solution Using the Microsoft Agent Framework

> **Measurable Learning Objective:** By the end of this guide, you will be able to evaluate and select from five multi-agent orchestration patterns (Sequential, Concurrent/Fan-Out, Handoff, Group Chat, and Magentic), implement code-first multi-agent pipelines using `SequentialBuilder` in the Microsoft Agent Framework, and coordinate state and message routing across specialized autonomous agents.

---

## 1. The Multi-Agent Paradigm Shift

* **The Single-Agent Horizon:** A monolithic agent overloaded with dozens of unrelated tool definitions, conflicting operational personas, and sprawling instructions inevitably suffers from prompt bloat, cognitive interference, and high token costs.
* **The Division of Labor:** Decomposing complex enterprise workflows into a cooperative team of lightweight, highly specialized autonomous agents yields superior determinism, modular testability, and isolated failure domains.

---

## 2. Taxonomy of Five Multi-Agent Orchestration Patterns

Derived from the convergence of AutoGen's multi-agent runtime into the Microsoft Agent Framework, architects utilize five standard coordination patterns:

```
+---------------------------------------------------------------------------------+
|                       MULTI-AGENT ORCHESTRATION TAXONOMY                        |
+---------------------------------------------------------------------------------+
|  PATTERN            | EXECUTION TOPOLOGY            | BEST APPLICATION          |
+---------------------+-------------------------------+---------------------------+
|  1. Sequential      | Linear pipeline               | Deterministic multi-stage |
|                     | (Agent A -> Agent B -> Agent C| processing (Draft -> Edit)|
+---------------------+-------------------------------+---------------------------+
|  2. Concurrent      | Parallel Fan-Out / Fan-In     | Batch parsing, multi-angle|
|     (Fan-Out)       | with central collector        | risk evaluations          |
+---------------------+-------------------------------+---------------------------+
|  3. Handoff         | Dynamic routing delegation    | Triage routing into       |
|                     | between specialist peers      | domain specialist queues  |
+---------------------+-------------------------------+---------------------------+
|  4. Group Chat      | Central manager coordinating  | Collaborative debate,     |
|                     | turns over a shared ledger    | cross-functional review   |
+---------------------+-------------------------------+---------------------------+
|  5. Magentic        | Self-organizing orchestrator  | High-uncertainty incident |
|     (Adaptive)      | with emergent task planning   | remediation (SRE on-call) |
+---------------------------------------------------------------------------------+
```

```
                          ORCHESTRATION PATTERN COMPARISON
                                         |
         +-------------------------------+-------------------------------+
         |                                                               |
         v                                                               v
[ DETERMINISTIC PATH ]                                      [ NON-DETERMINISTIC / EMERGENT ]
  * Sequential (A -> B -> C)                                  * Handoff (A delegates to B or C)
  * Concurrent Fan-Out (Parallel Workers)                     * Group Chat (Manager routes turn-by-turn)
                                                              * Magentic (Orchestrator adapts dynamically)
```

---

## 3. Deep Dive: Group Chat vs. Magentic Orchestration

### 3.1 Group Chat Orchestration
* **Shared Context Ledger:** All participating agents share access to a central conversation history; context is never lost when turns change.
* **Manager Arbitration:** The Group Chat Manager evaluates the current state of the whiteboard, determines which specialist (e.g., Legal, Security, or Engineering) is required to contribute next, and halts when consensus is reached.

### 3.2 Magentic Orchestration (Adaptive Incident Response)
* **Problem Space:** Highly complex, non-linear scenarios where the optimal remediation path cannot be predicted at kickoff (e.g., Production Outage SRE on-call).
* **Dynamic Step-by-Step Evolution:**
  1. Incident alert triggers Orchestrator: `"Production Web API returning 500 errors."`
  2. Orchestrator inspects available agent pool and dynamically dispatches **Network Connectivity Agent**.
  3. Connectivity Agent confirms TCP reachability but reports HTTP 500 internal application faults.
  4. Orchestrator appends finding to global ledger and dispatches **Telemetry Logging Agent** to inspect trace spans.
  5. Logging Agent identifies database connection pool exhaustion.
  6. Orchestrator adapts plan and dispatches **Database Scaling Agent** to restart pool and increase capacity.

---

## 4. Implementation Walkthrough: Customer Feedback Sequential Pipeline

### 4.1 Architecture of the Sequential Pipeline

```
[ RAW USER FEEDBACK ]
         |
         v
+-----------------------------------------------------------------------+
|  AGENT 1: SUMMARIZER                                                  |
|  - Condenses noisy user complaint into one crisp, objective sentence  |
+-----------------------------------------------------------------------+
         |
         | Summarized Issue String
         v
+-----------------------------------------------------------------------+
|  AGENT 2: CLASSIFIER                                                  |
|  - Categorizes into: Positive, Negative, Bug, or Feature Request     |
+-----------------------------------------------------------------------+
         |
         | Category String + Summary
         v
+-----------------------------------------------------------------------+
|  AGENT 3: ACTION AGENT                                                |
|  - Formulates concrete product engineering backlog recommendation     |
+-----------------------------------------------------------------------+
         |
         v
[ CONSOLIDATED TRIAGE ARTIFACT ]
```

### 4.2 Implementation Code (`agent_framework.orchestrations`)

```python
import asyncio
import os
from azure.identity import AzureCliCredential
from agent_framework.azure import AzureOpenAIResponseClient
from agent_framework.orchestrations import SequentialBuilder

async def main():
    # 1. Initialize Pluggable Model Provider
    chat_client = AzureOpenAIResponseClient(
        endpoint=os.environ["AZURE_AI_PROJECT_ENDPOINT"],
        deployment_name="gpt-4.1",
        credential=AzureCliCredential()
    )

    # 2. Instantiate Specialized Worker Agents
    summarizer = chat_client.as_agent(
        name="FeedbackSummarizer",
        instructions="Condense customer feedback into exactly one concise, objective sentence."
    )

    classifier = chat_client.as_agent(
        name="FeedbackClassifier",
        instructions="Classify the summarized feedback strictly as: 'Positive', 'Negative', 'Bug', or 'Feature_Request'."
    )

    action_agent = chat_client.as_agent(
        name="BacklogActionAgent",
        instructions=(
            "Based on the summary and classification, provide a concrete engineering "
            "recommendation (e.g., 'Log backlog ticket for UX enhancement', 'Escalate to SRE')."
        )
    )

    # 3. Assemble Pipeline with SequentialBuilder
    workflow = (
        SequentialBuilder(participants=[summarizer, classifier, action_agent])
        .build()
    )

    # 4. Ingest Raw Input
    customer_feedback = (
        "I use the metrics dashboard every single day and it works well overall. "
        "However, when I work late at night, the bright white interface is blinding. "
        "If you added an automatic dark mode toggle, it would be much more comfortable."
    )

    print(f"[Input Feedback]: {customer_feedback}\n")

    # 5. Execute Async Workflow Run
    outputs = []
    async for event in workflow.run(customer_feedback):
        if event.type == "output":
            outputs.append(event.message)

    # 6. Display Step-by-Step Pipeline Results
    for idx, msg in enumerate(outputs, start=1):
        print(f"Step {idx} ({msg.sender}) > {msg.text}")

if __name__ == "__main__":
    asyncio.run(main())
```

---

## 5. Summary & Verification Checklist

### 5.1 Key Takeaways

* **Decomposition over Monoliths:** High-performing AI solutions isolate responsibilities across cooperating specialist agents rather than overloading a single prompt.
* **Deterministic vs. Adaptive Orchestration:** Use **Sequential** or **Concurrent Fan-Out** when the workflow steps are fixed and predictable; use **Handoff**, **Group Chat**, or **Magentic** when routing decisions emerge dynamically from runtime data.
* **Shared Ledger Context:** Group Chat and Magentic orchestrations maintain collective conversation history, ensuring downstream agents possess complete situational awareness.
* **Code-First Composition:** The Microsoft Agent Framework's `orchestrations` module delivers production-grade multi-agent builders without coupling code to portal graphical UIs.

### 5.2 Practical Verification Checklist

| Status | Verification Step | Expected Outcome |
| :---: | :--- | :--- |
| [ ] | Define Agent Personas | Summarizer, Classifier, and Action agents instantiated with focused instructions. |
| [ ] | Sequential Graph Construction | `SequentialBuilder(participants=[...]).build()` completes without error. |
| [ ] | State Passing Across Steps | Output of Summarizer is verifiably ingested as input by Classifier. |
| [ ] | Categorization Correctness | Dark mode prompt successfully classified as `Feature_Request`. |
| [ ] | Backlog Recommendation Output | Action agent outputs actionable engineering task linking summary and classification. |
| [ ] | Multi-Agent Pattern Selection | Architectural design selects Group Chat/Magentic for collaborative or high-uncertainty tasks. |
