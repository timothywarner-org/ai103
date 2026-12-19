# AI-103 Episode 1: Plan and Prepare to Develop AI Solutions on Azure

> **Measurable Learning Objective:** By the end of this guide, you will be able to provision a Microsoft Foundry resource and project, navigate the NextGen Foundry portal hierarchy, configure Visual Studio Code with the Microsoft AI Toolkit extension, contrast the OpenAI SDK with the Microsoft Foundry SDK, and map Azure's six Responsible AI principles across an agent's lifecycle.

---

## 1. Executive Context: The Enterprise AI Support Agent Scenario

* **Business Problem:** Engineering teams are increasingly tasked with shipping production-grade customer support agents under aggressive delivery schedules and strict governance constraints.
* **Core Capabilities Required:**
  * **Voice Processing:** Ingest and transcribe incoming customer audio calls in real time.
  * **Data Grounding:** Query enterprise policy repositories so that agent responses reflect verified internal business rules rather than ungrounded model hallucinations.
  * **Deterministic API Execution:** Call internal backend APIs to execute authenticated actions, such as opening support tickets or updating customer account records.
* **Engineering Decisions:**
  * **Resource Allocation:** Choosing Foundry resources that satisfy throughput requirements without budget overruns.
  * **Safety and Governance:** Enforcing safety guardrails, data privacy, and deterministic behavior at every execution layer.
  * **Operational Productionization:** Moving beyond prototype scripts to resilient, monitored architectures.

---

## 2. Course Roadmap & Progression Model

```
+---------------------------------------------------------------------------------------+
|                                AI-103 CURRICULUM ROADMAP                              |
+---------------------------------------------------------------------------------------+
|  Topic 1: Foundations of Generative AI Apps                                           |
|  - Platform architecture (Foundry Portal & SDKs)                                      |
|  - Chat interface design, tool-calling mechanics, and Retrieval-Augmented Generation   |
|  - Embedding Responsible AI governance from inception                                 |
+-------------------------------------------+-------------------------------------------+
                                            |
                                            v
+---------------------------------------------------------------------------------------+
|  Topic 2: Agents that Act & Multi-Agent Orchestration                                 |
|  - Transitioning from reactive prompt-response applications to autonomous agents      |
|  - Extending reasoning with Model Context Protocol (MCP) and custom tool integration  |
|  - Multi-agent coordination and state management                                      |
+-------------------------------------------+-------------------------------------------+
                                            |
                                            v
+---------------------------------------------------------------------------------------+
|  Topic 3: Voice, Speech, and Real-Time Multimodal Interaction                         |
|  - Ingesting speech and synthesizing audio via Azure Speech & Language services       |
|  - Real-time conversational audio loops (Voice Live)                                  |
|  - Cross-language real-time translation pipelines                                     |
+-------------------------------------------+-------------------------------------------+
                                            |
                                            v
+---------------------------------------------------------------------------------------+
|  Topic 4: Vision, Document Understanding, and Knowledge Mining                        |
|  - Multimodal vision models and image/video generation                                |
|  - Structured information extraction from complex documents (Content Understanding)   |
|  - Enterprise vector indexing and retrieval with Azure AI Search                      |
+---------------------------------------------------------------------------------------+
```

* **The Core Progression Model:**
  * **Apps that Respond:** Baseline systems that take user inputs, prompt a foundational model, and return formatted answers. Fluency in prompt construction and retrieval grounding is a mandatory prerequisite.
  * **Agents that Act:** Stateful systems that deliberate, invoke external APIs, execute multi-step workflows, and alter external system states.

---

## 3. Microsoft Foundry Platform Architecture

### 3.1 The Anatomy of an AI Agent

An autonomous system requires distinct anatomical components to function beyond pure text completion:

```
                  +----------------------------------------------+
                  |                 THE AGENT                    |
                  +----------------------------------------------+
                                         |
         +-------------------------------+-------------------------------+
         |                               |                               |
         v                               v                               v
+------------------+            +------------------+            +------------------+
|    THE BRAIN     |            |  ARMS & LEGS     |            |    KNOWLEDGE     |
| (Selected Model) |            |  (Tools & APIs)  |            |   (Enterprise)   |
+------------------+            +------------------+            +------------------+
| - GPT-4.1 / SLMs |            | - Internal APIs  |            | - RAG Indexes    |
| - Reasoning loop |            | - MCP Connectors |            | - Policy Docs    |
| - Parameterized  |            | - Specialized AI |            | - Live Inventory |
|   public data    |            |   Services       |            | - Cutoff updates |
+------------------+            +------------------+            +------------------+
```

* **The Brain (Foundational Models):**
  * Serves as the central reasoning and language-generation engine.
  * Operates strictly over pre-trained parameter weights with defined training cutoff dates.
  * Lacks native awareness of proprietary enterprise data or real-time context.
* **The Arms and Legs (Tools and Connectors):**
  * Provide external execution capabilities, enabling the model to affect databases, ticket queues, and messaging layers.
  * Interfaces include Model Context Protocol (MCP) servers, Azure Functions, REST endpoints, and purpose-built cognitive tools.
* **The Knowledge (Grounding Data):**
  * Supplies private enterprise context: inventory catalogs, HR policies, and compliance manuals.
  * Eliminates model obsolescence and grounds inferences in deterministic corporate facts.

### 3.2 Resource vs. Project Hierarchy

Microsoft Foundry structures deployments into an explicit parent-child governance model:

```
+------------------------------------------------------------------------+
|  FOUNDRY RESOURCE (Host Container / Landing Zone)                      |
|  - Boundary for Azure Compute, Network Infrastructure, and Security    |
|  - Bound to specific Azure Subscription, Resource Group, and Region   |
+------------------------------------------------------------------------+
                                    |
                                    +-- Contains 1 to N child workspaces
                                    |
                                    v
+------------------------------------------------------------------------+
|  FOUNDRY PROJECT (Operational Workspace)                              |
|  - Deployed AI Models (e.g., GPT-4.1 endpoints, fine-tuned SLMs)       |
|  - Agent Definitions & Instruction Prompt Configs                     |
|  - Configured Knowledge Indexes & Data Grounding Connections          |
|  - Tool Registrations & AI Services Endpoints                         |
+------------------------------------------------------------------------+
```

* **Foundry Resource (Parent):**
  * Acts as the physical cloud infrastructure landing zone.
  * Enforces networking isolation, compute capacity, virtual network integration, and subscription-level billing boundaries.
* **Foundry Project (Child):**
  * Serves as the collaborative development and execution workspace.
  * Multiple independent projects can coexist under a single Foundry Resource to share underlying compute and network topologies while isolating model deployments, data connections, and agent state.

---

## 4. Purpose-Built AI Tools vs. Generative Models

While modern Large Language Models (LLMs) handle generalized reasoning, purpose-built Azure AI Services (historically termed Cognitive Services) remain technically and economically superior for specialized perception and deterministic document tasks:

| Service Category | Native Foundry Tooling | Primary Operational Function | Architectural Rationale |
| :--- | :--- | :--- | :--- |
| **Natural Language** | Azure Language in Foundry Tools | Language detection, named entity recognition (NER), key phrase extraction, PII redaction. | Low latency, deterministic parsing without consuming generative token quotas. |
| **Acoustic & Voice** | Azure Speech Services | Speech-to-Text (STT), Text-to-Speech (TTS), real-time Voice Live agent loops. | Decouples audio encoding from reasoning models, enabling small, cost-efficient language models to handle voice interactions. |
| **Localization** | Azure Translator | Low-latency neural machine translation across 100+ languages. | Dedicated translation engines provide deterministic vocabulary mapping without prompt drift. |
| **Document Intelligence** | Content Understanding & Document Intelligence | Optical Character Recognition (OCR), key-value extraction from PDFs, invoices, forms, and receipts. | Preserves bounding boxes, table structures, and reading order that raw LLM vision tokens often distort. |

💡 **Architectural Best Practice:** Deploy specialized micro-models for perception (e.g., speech transcription and document OCR), piping their deterministic structured output into the core LLM reasoning loop.

---

## 5. Portal Walkthrough: Navigating `ai.azure.com`

### 5.1 Project Creation Step-by-Step

1. **Access the Portal:** Navigate to `ai.azure.com`.
2. **Verify NextGen Interface:** Confirm the **New Foundry** toggle switch at the top of the interface is **Active**.
3. **Initiate Creation:** Click **Create new project**.
4. **Configure Project Identity:** Enter a project name (system defaults to `<username>-<randomId>`).
5. **Configure Advanced Infrastructure:**
   * **Foundry Resource:** Defaults to `<projectName>-resource`.
   * **Target Region:** Select geographic region (e.g., `East US 2`).
     * ⚠️ **Critical Constraint:** Selected region governs where physical model inference compute is provisioned. While additional projects can be spun up in alternate regions, cross-region model routing introduces latency and compliance implications.
   * **Subscription & Resource Group:** Select the target Azure subscription and allocate or create a dedicated resource group.
6. **Finalize:** Click **Create** and wait for deployment confirmation.

### 5.2 NextGen Portal Navigation Lifecycle

The New Foundry portal arranges capabilities into operational tabs reflecting the AI development lifecycle:

* **Home:**
  * Hosts project-level connection credentials.
  * Primary utility: One-click extraction of **Target API Endpoints** and access keys required for SDK and local IDE connections.
* **Discover:**
  * Pre-deployment exploration catalog.
  * Contains foundational model benchmarks, starter agent templates, pre-packaged tools, and end-to-end sample solutions.
* **Build (Primary Development Engine):**
  * **Agents:** Canvas for defining agent behavior, instruction sets, and orchestration.
  * **Models:** Deployment management (e.g., fast deploying `GPT-4.1`), playground testing, and prompt engineering.
  * **Fine-Tuning:** Hyperparameter training workflows to customize model weight behaviors for domain-specific tasks.
  * **Tools & Knowledge:** Interface to configure external vector stores, search indexes, and custom tool schemas.
  * **AI Services:** Catalog of pre-provisioned cognitive tools (Speech, Language, Vision) ready to attach without separate infrastructure deployments.
* **Operate (Governance & Administration):**
  * **Assets:** Centralized inventory of all deployed models, active agents, and attached tools across projects.
  * **Security & Governance:** Compliance dashboards, guardrail enforcement rules, content safety filters, and organizational policies.
  * **Quota & Throughput Management:** Fleet-wide visibility into allocated tokens-per-minute (TPM) and model capacity across multiple projects.
  * **Admin:** Project lifecycle and role-based access control (RBAC) assignments.

---

## 6. Developer Tooling & SDK Selection Framework

### 6.1 IDE Integration: Visual Studio Code

* **Extension Architecture:**
  * Install the **Microsoft AI Toolkit** extension from the Visual Studio Code Marketplace.
  * The AI Toolkit automatically manages dependencies and provisions the **Foundry Extension**.
* **Copilot Integration:**
  * Pre-built AI Toolkit skills inject domain-aware context into GitHub Copilot, facilitating scaffold generation for agent tools, prompt templates, and SDK connections.

### 6.2 SDK Decision Architecture

Developers can interact with Azure AI resources across three distinct layers:

```
                                  CLIENT APPLICATION
                                          |
          +-------------------------------+-------------------------------+
          |                               |                               |
          v                               v                               v
+-------------------+           +-------------------+           +-------------------+
|     REST API      |           |    OpenAI SDK     |           |    Foundry SDK    |
+-------------------+           +-------------------+           +-------------------+
| - Raw HTTP calls  |           | - Model-direct    |           | - Full Agentic    |
| - Language agnostic|          |   inference       |           |   architecture    |
| - Verbose, manual |           | - Simple chats    |           | - Native grounding|
|   error & auth    |           | - Lightweight     |           |   & tool bindings |
|   handling        |           |   completions     |           | - Multi-agent orchestration|
+-------------------+           +-------------------+           +-------------------+
```

* **Direct REST API:**
  * Operates as the underlying HTTP protocol across all Azure services.
  * Suitable for unsupported programming languages, but inefficient for rapid development due to boilerplate token management and serialization requirements.
* **OpenAI SDK:**
  * Standard client library targeting direct model endpoints.
  * Ideal when application requirements are strictly limited to synchronous chat completions, streaming responses, or basic prompt-in/text-out interactions.
* **Microsoft Foundry SDK:**
  * High-level enterprise framework designed specifically for agentic solutions.
  * Natively streamlines state management, data grounding connections, tool registration, vector index retrieval, and multi-agent orchestration.
* **Specialized AI Service SDKs:**
  * Independent libraries for Azure Speech, Azure Language, and Document Intelligence.
  * Can be invoked directly as standalone client libraries or bound as function tools within the Foundry SDK agent runtime.

---

## 7. Responsible AI: The Six Guiding Principles

Microsoft enforces six governing pillars across the entire design, build, and operational lifecycle of an AI solution:

```
+---------------------------------------------------------------------------------+
|                       SIX PRINCIPLES OF RESPONSIBLE AI                          |
+---------------------------------------------------------------------------------+
|  1. Fairness           | Models must treat all demographic groups impartially   |
|                        | without systemic bias.                                 |
+------------------------+--------------------------------------------------------+
|  2. Reliability/Safety | Systems must operate within bounded, deterministic      |
|                        | operational limits and fail gracefully under stress.   |
+------------------------+--------------------------------------------------------+
|  3. Privacy/Security   | Customer and enterprise data must never leak into      |
|                        | foundational model training sets or untrusted logs.    |
+------------------------+--------------------------------------------------------+
|  4. Inclusiveness      | Interfaces must remain accessible to users of all     |
|                        | physical abilities and languages.                      |
+------------------------+--------------------------------------------------------+
|  5. Transparency       | Users must be explicitly notified that they are         |
|                        | interacting with an automated AI system.               |
+------------------------+--------------------------------------------------------+
|  6. Accountability     | Human architects and operators retain ultimate         |
|                        | legal and operational responsibility for outcomes.     |
+---------------------------------------------------------------------------------+
```

### 7.1 Implementation Touchpoints in Solution Architecture

* **Data Selection & Grounding:** Audit enterprise data ingested into vector databases for historical bias, outdated guidance, and sensitive customer PII.
* **System Prompt Guardrails:** Embed explicit operational boundaries, non-negotiable tone constraints, and refusal rules directly into model instructions.
* **Content Safety Filters:** Configure active filtering layers in Foundry to detect, intercept, and block prompt injection, jailbreak attempts, hate speech, and self-harm content.
* **User Experience (UX) Disclosure:** Implement clear UI disclaimers identifying AI-generated content, provide citations for all grounded statements, and expose fallback paths to human customer service representatives.
* **Continuous Evaluation:** Run automated evaluation suites in the Operate dashboard to benchmark response quality, groundedness, and toxicity before and after production deployments.

---

## 8. Summary & Verification Checklist

### 8.1 Key Takeaways

* Microsoft Foundry serves as Azure's unified enterprise portal and runtime for generative models, purpose-built cognitive tools, data grounding, and agent orchestration.
* A **Foundry Resource** establishes physical network, compute, and regional boundaries; a **Foundry Project** serves as the operational workspace containing specific models, agents, and tool configurations.
* While LLMs act as the central reasoning core ("the brain"), specialized AI Services ("the arms, legs, and senses") provide cost-effective and deterministic voice, translation, and document parsing capabilities.
* Visual Studio Code paired with the **Microsoft AI Toolkit** extension and the **Microsoft Foundry SDK** forms the recommended enterprise developer stack.
* The **Six Responsible AI Principles** must be engineered into the solution architecture from Day 1 via data curation, system prompt boundaries, content filters, and continuous evaluation.

### 8.2 Practical Verification Checklist

| Status | Verification Step | Expected Outcome |
| :---: | :--- | :--- |
| [ ] | Log into `ai.azure.com` | NextGen Foundry toggle is switched **ON**. |
| [ ] | Create Foundry Project & Resource | Project is provisioned in target region (e.g., `East US 2`) with accompanying resource container. |
| [ ] | Retrieve Project Endpoints | Base URI and API keys are verified from the **Home** tab. |
| [ ] | Model Deployment Test | Foundational model (e.g., `GPT-4.1`) is deployed in the **Build > Models** tab and responds in the Playground. |
| [ ] | Local Dev Environment Setup | Visual Studio Code has the **Microsoft AI Toolkit** extension installed and authenticated to the Azure subscription. |
| [ ] | SDK Strategy Selection | Architecture plan designates OpenAI SDK for simple completions and Foundry SDK for agentic tool/grounding orchestration. |
| [ ] | Governance Baseline | Solution architecture maps safety filters, system prompt guardrails, and data grounding against all six Responsible AI pillars. |
