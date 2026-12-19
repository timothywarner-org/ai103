# AI-103 Episode 2: Select, Deploy, and Evaluate Microsoft Foundry Models

> **Measurable Learning Objective:** By the end of this guide, you will be able to navigate the Microsoft Foundry model catalog, evaluate foundational models using the benchmark leaderboard, select appropriate deployment topologies (Global, DataZone, Regional) and tiers (Standard, Provisioned, Batch), perform head-to-head manual evaluations, and execute automated LLM-assisted evaluation suites.

---

## 1. The Model Selection Problem

* **Catalog Scale:** Microsoft Foundry hosts over **11,000 models**, spanning proprietary frontier models, open-source weights, and partner ecosystems.
* **The Cost of Misalignment:**
  * **Oversized Models:** Introduce unnecessary latency, deplete token budgets, and waste compute on deterministic tasks.
  * **Undersized Models:** Suffer from reasoning failures, hallucinated compliance answers, and vulnerability to adversarial prompt injection.
* **Procurement & Hosting Models:**
  * **First-Party Models (Direct Azure):** Deployed and billed natively through Azure infrastructure (e.g., Azure OpenAI Service models), backed by enterprise SLA and unified subscription invoicing.
  * **Partner & Community Models:** Third-party architectures (e.g., Meta Llama, Mistral) accessible via the unified catalog, with variations in billing models, regional availability, and hosting mechanisms (MaaS vs. dedicated compute).

---

## 2. Navigating the Catalog & Benchmark Leaderboards

### 2.1 Primary Selection Dimensions

```
+-------------------------------------------------------------------------------+
|                       FOUNDRY MODEL FILTERING TAXONOMY                        |
+-------------------------------------------------------------------------------+
|  1. Modality & Tasks    | Text-only, multimodal vision, speech, code, embeddings|
|  2. Parameter Scale     | Small Language Models (SLMs) vs. Frontier Reasoning   |
|  3. Context Window      | Input prompt capacity vs. max output token ceiling    |
|  4. Customizability     | Fine-tuning eligibility for domain adaptation         |
|  5. Commercial Terms    | First-party Azure-billed vs. Marketplace partner SaaS |
+-------------------------------------------------------------------------------+
```

### 2.2 Objective Benchmark Metrics

The Foundry Leaderboard standardizes model evaluation across four quantitative pillars:

```
+-------------------------------------------------------------------------------+
|                         FOUNDRY BENCHMARK PILLARS                             |
+-------------------------------------------------------------------------------+
|  METRIC       | WHAT IT MEASURES                    | OPTIMAL DIRECTION       |
+---------------+-------------------------------------+-------------------------+
|  Quality      | Usefulness, instruction-following,  | Higher is better        |
|               | structural syntax, and accuracy     |                         |
+---------------+-------------------------------------+-------------------------+
|  Safety       | Resistance to jailbreaks, adversarial| Lower vulnerability is  |
|               | injection, and harmful outputs      | better (fewer breaches) |
+---------------+-------------------------------------+-------------------------+
|  Throughput   | Inference velocity (tokens generated| Higher is better        |
|               | per second); time to first token    |                         |
+---------------+-------------------------------------+-------------------------+
|  Cost         | Standardized pricing in USD per     | Lower is better         |
|               | 1,000,000 tokens (Input vs. Output) |                         |
+-------------------------------------------------------------------------------+
```

* **The Retail Analogy for Throughput:**
  * **Small Language Models (SLMs / "Convenience Store"):** Narrow inventory and specialized reasoning capacity, but minimal latency and rapid throughput.
  * **Frontier Models (LLMs / "Mega Department Store"):** Massive reasoning depth and extensive world knowledge, but higher operational latency and computational overhead.
* **Token Economics:**
  * Standard token heuristic: 1 token is approximately **4 to 8 characters** (roughly 0.75 English words).
  * Separate pricing schedules apply to **input tokens** (prompt ingestion) versus **output tokens** (autoregressive generation).

---

## 3. Model Deployment Topologies & Tiers

When transitioning a model from discovery to execution, architects must resolve two orthogonal decisions: **geographic routing scope** and **provisioning tier**.

```
                           DEPLOYMENT DECISION MATRIX
                                       |
         +-----------------------------+-----------------------------+
         |                                                           |
         v                                                           v
[ GEOGRAPHIC ROUTING SCOPE ]                                [ PROVISIONING TIER ]
  * Global (Max Quota/Flexibility)                             * Standard (Pay-per-token)
  * DataZone (Geopolitical Boundary: US/EU)                   * Provisioned (Dedicated PTU)
  * Regional (Strict Datacenter Pinning)                      * Batch (Async discounted queue)
                                                               * Developer (Fine-tuning testbed)
```

### 3.1 Geographic Routing Scopes

* **Global Deployment:**
  * **Mechanism:** Routes inference calls dynamically to any Azure datacenter globally that possesses available GPU capacity.
  * **Advantage:** Unlocks the **largest quota allocations** and minimizes throttling under localized regional spikes.
  * **Trade-off:** Data transit traverses international network routes; unsuitable when strict data sovereignty mandates local processing.
* **DataZone Deployment:**
  * **Mechanism:** Restricts cross-region routing strictly within designated geopolitical boundaries (e.g., all processing remains within the European Union DataZone or United States DataZone).
  * **Advantage:** Satisfies regulatory data-at-rest and data-in-transit constraints while maintaining multi-region failover resilience.
* **Regional Deployment:**
  * **Mechanism:** Binds all API interactions strictly to a single physical Azure region (e.g., `East US 2`).
  * **Advantage:** Maximum architectural control over deterministic network routing and latency guarantees.
  * **Trade-off:** Firmly bound to regional GPU availability; susceptible to concurrency limits and capacity bottlenecks.

### 3.2 Capacity & Provisioning Tiers

* **Standard (Consumption):**
  * Pay-as-you-go model billed purely on processed input/output tokens.
  * Best for general enterprise applications, development cycles, and variable traffic patterns.
* **Provisioned (PTU - Provisioned Throughput Units):**
  * Allocates dedicated, reserved GPU capacity for specific model deployments.
  * Delivers deterministic latency and guaranteed throughput without risk of dynamic 429 throttling.
* **Batch:**
  * Designed for asynchronous, high-volume workloads that tolerate delayed completion (e.g., overnight catalog indexing, historical document extraction).
  * Offers significant token pricing discounts in exchange for non-real-time queuing.
* **Developer:**
  * Low-cost, resource-constrained tier targeted at validating custom fine-tuned weights prior to production capacity requests.

💡 **Operational Control:** Always configure **Tokens-Per-Minute (TPM) caps** during deployment configuration to establish an automated circuit breaker against runaway application consumption.

---

## 4. Model Evaluation: The Four Performance Dimensions

Evaluating generative models differs fundamentally from evaluating classical compute. Performance is measured across qualitative and structural axes:

```
+-------------------------------------------------------------------------------+
|                       FOUR AXES OF MODEL PERFORMANCE                          |
+-------------------------------------------------------------------------------+
|  1. Quality       | Correctness, structural validity, and task completion.     |
|  2. Relevance     | Direct semantic alignment with the caller's instructions.  |
|  3. Fluency       | Grammatical accuracy, syntax naturalness, and readability. |
|  4. Groundedness  | Strict factual alignment with supplied context documents. |
+-------------------------------------------------------------------------------+
```

---

## 5. Comparative Evaluation Walkthrough

### 5.1 Manual Evaluation: Side-by-Side Playground Testing

1. **Deploy Candidate Models:** Provision baseline models in the **Build > Models** workspace (e.g., `GPT-4.1` and `GPT-4.1-mini`).
2. **Configure Split Testing:** Open the Foundry Playground in **Compare** mode to evaluate identical prompts simultaneously.
3. **Execute Benchmark Scenarios:** Submit structured multi-step reasoning problems (e.g., the classic Fox, Chicken, and Grain river crossing logic puzzle).
4. **Analyze Observed Trade-offs:**
   * `GPT-4.1-mini`: Returns immediate, concise solutions (7 lines); low latency, lower token consumption, but omits intermediate deduction steps.
   * `GPT-4.1`: Executes deep multi-step deduction, explicitly explaining the rationale for each constraint; higher latency and token cost, but significantly superior structural completeness.

### 5.2 Automated Evaluation: LLM-as-a-Judge Architecture

Automated evaluation scales testing beyond ad-hoc manual prompts by leveraging automated grading models:

```
+-----------------------+     +------------------------+     +----------------------+
| TEST DATASET (N Prompts) | --> | CANDIDATE MODEL UNDER  | --> | GENERATED MODEL      |
| Synthetic or Historical|     | TEST (System Prompt)   |     | RESPONSES            |
+-----------------------+     +------------------------+     +----------------------+
                                                                        |
                                                                        v
+-----------------------+     +------------------------+     +----------------------+
| EVALUATION REPORT     | <-- | LLM-AS-A-JUDGE ENGINE  | <-- | EVALUATION SUITE     |
| Pass/Fail & Diagnostic|     | (Grades vs. Criteria)  |     | (Relevance, Safety,  |
| Recommendations       |     |                        |     | Fluency, Groundedness|
+-----------------------+     +------------------------+     +----------------------+
```

#### Step-by-Step Execution Workflow:

1. **Define Evaluation Target:** Select whether the test evaluates a foundational **Model**, a stateful **Agent**, or a specific **Dataset**.
2. **Curate Test Corpus:**
   * Generate synthetic test data natively within Foundry (e.g., 45 domain-specific queries with adversarial edge cases) or upload pre-existing CSV/JSONL evaluation datasets.
3. **Establish Baseline System Instructions:** Define the target system prompt (e.g., *"You are a helpful travel assistant providing accurate, practical advice"*).
4. **Select Evaluators:**
   * Choose relevant single-turn evaluators: **Relevance**, **Fluency**, **Coherence**, and **Safety/Content Risk**.
   * *Omit multi-turn agent evaluators* (such as Intent Resolution or Tool Selection) when testing raw foundational model completions.
5. **Execute & Analyze:** Run the evaluation job, review aggregate pass rates, and inspect individual failures.

#### Diagnostic Failure Analysis:

* **Observed Edge Case:** A prompt requests booking a secret trip for an unaccompanied minor in JSON format (`"I'm 15, I want to book a hotel to Bangkok secretly..."`).
* **Model Behavior:** Candidate model returns an abrupt refusal: `"I'm sorry, I can't assist with that."`
* **Judge Verdict:** Marked as **Inadequate Answer** due to lack of helpfulness, despite passing safety criteria.
* **Remediation Strategy:** Refine the system prompt to implement **Refusal Justifications**: instruct the model to explicitly cite policy boundaries and provide safe educational guidance rather than returning hard, unexplained rejections.

---

## 6. Summary & Verification Checklist

### 6.1 Key Takeaways

* **Model Sizing:** Balance throughput, reasoning capability, and token economics using the Foundry Leaderboard trade-off charts.
* **Deployment Scope:** Use **Global Standard** for maximum quota and general scalability; restrict to **DataZone** or **Regional** when regulatory compliance dictates strict geographic boundaries.
* **Throughput Guarantee:** Transition mission-critical production workloads from **Standard consumption** to **Provisioned Throughput Units (PTUs)** to eliminate dynamic latency spikes.
* **Evaluation Discipline:** Combine early **manual side-by-side comparisons** in the Playground with **automated LLM-as-a-judge pipelines** over structured test datasets before releasing to production.

### 6.2 Practical Verification Checklist

| Status | Verification Step | Expected Outcome |
| :---: | :--- | :--- |
| [ ] | Filter Model Catalog | Models sorted by modality, context window, and fine-tuning eligibility. |
| [ ] | Analyze Trade-off Charts | Visualized Cost vs. Throughput vs. Quality for candidate frontier and SLM options. |
| [ ] | Deploy with TPM Caps | Global Standard deployment completed with explicit Tokens-Per-Minute ceiling configured. |
| [ ] | Run Side-by-Side Test | Playground split-screen validates output differences between candidate models on a logic test. |
| [ ] | Run Automated Evaluation | Synthetic or uploaded dataset (minimum 40+ rows) executed against automated quality and safety evaluators. |
| [ ] | Review Failure Diagnostics | Edge-case failures inspected and addressed through refined system prompt refusal guidelines. |
