# AI-103 Episode 6: Implement a Responsible Generative AI Solution in Microsoft Foundry

> **Measurable Learning Objective:** By the end of this guide, you will be able to execute the four-stage Responsible AI lifecycle (Map, Measure, Mitigate, Manage), architect a four-layer defense-in-depth mitigation model, configure and tune Microsoft Foundry content safety guardrails across multiple severity thresholds, inspect intervention points for user inputs, model outputs, and external tool calls, and establish automated monitoring pipelines.

---

## 1. The Operational Reality of Non-Deterministic Systems

* **The Core Paradox:** Autoregressive generative models derive their business value from non-deterministic synthesis, which simultaneously constitutes their primary operational liability.
* **Adversarial & Unintended Harms:**
  * **Direct Prompt Injection:** User inputs crafted to override foundational system instructions and jailbreak operational boundaries.
  * **Indirect Prompt Injection:** Malicious payloads embedded within external documents, search results, or API responses retrieved during tool execution.
  * **Harm Categories:** Hate speech, self-harm encouragement, sexual content, violent depictions, copyright infringement (unattributed open-source code/text), and PII leakage.

---

## 2. The Four-Stage Responsible AI Lifecycle

Responsible AI requires an iterative engineering lifecycle rather than a single pre-flight compliance check:

```
+---------------------------------------------------------------------------------+
|                       RESPONSIBLE AI LIFECYCLE PIPELINE                         |
+---------------------------------------------------------------------------------+
|  1. MAP       | Identify potential harms, attack vectors, and societal risks    |
|               | specific to the business domain and user personas.              |
+---------------+-----------------------------------------------------------------+
|  2. MEASURE   | Quantitatively evaluate baseline system outputs against mapped  |
|               | risk vectors using synthetic adversarial red-teaming datasets.  |
+---------------+-----------------------------------------------------------------+
|  3. MITIGATE  | Deploy layered defenses across UX, system prompts, safety       |
|               | systems (guardrails), and base model selections.                |
+---------------+-----------------------------------------------------------------+
|  4. MANAGE    | Continuously monitor production telemetry, log policy breaches, |
|               | and cycle feedback into subsequent mapping iterations.          |
+---------------------------------------------------------------------------------+
```

---

## 3. The Four-Layer Defense-in-Depth Framework

No single security mechanism guarantees safety. Enterprise applications must implement defense-in-depth across four distinct architectural tiers:

```
[ USER INTERACTION ]
         |
         v
+-----------------------------------------------------------------------+
|  LAYER 1: USER EXPERIENCE (UX) LEVEL                                  |
|  - Input character limits (reduces attack surface)                    |
|  - Max conversation turn limits (mitigates multi-turn context drift)  |
|  - Prominent AI usage disclosures and human escalation fallbacks      |
+-----------------------------------------------------------------------+
         |
         v
+-----------------------------------------------------------------------+
|  LAYER 2: SYSTEM INSTRUCTIONS & GROUNDING                             |
|  - Explicit operational boundaries, negative constraints, and tone    |
|  - Grounding in verified enterprise data sources                      |
|  * Note: Critical first line of defense, but NEVER sufficient alone   |
+-----------------------------------------------------------------------+
         |
         v
+-----------------------------------------------------------------------+
|  LAYER 3: SAFETY SYSTEM & GUARDRAILS (MICROSOFT FOUNDRY)             |
|  - Pre-Model Input Filter (Blocks jailbreaks before model invocation) |
|  - Post-Model Output Filter (Catches toxic or hallucinated outputs)   |
|  - External Tool Call Inspection (Blocks tainted tool responses)     |
+-----------------------------------------------------------------------+
         |
         v
+-----------------------------------------------------------------------+
|  LAYER 4: FOUNDATIONAL MODEL LEVEL                                    |
|  - Baseline model alignment and fine-tuned refusal behaviors         |
|  - Selecting models optimized for high safety benchmark indices       |
+-----------------------------------------------------------------------+
```

---

## 4. Foundry Content Safety & Custom Guardrail Architecture

Microsoft Foundry provisions the **Default V2 Guardrail System** on all new model deployments by default, enforcing medium-threshold blocking across standard harm categories.

```
                  FOUNDRY DUAL-INTERVENTION SAFETY PIPELINE
                                      |
+--------------+       [ INPUT FILTER ]        +---------------+
| INCOMING     | ====> | Evaluates for:        | ====> | FOUNDATION    |
| USER PROMPT  |       | - Direct Jailbreaks   |       | MODEL         |
+--------------+       | - Harm Thresholds     |       | (Inference)   |
                       +-----------------------+       +---------------+
                                                               |
+--------------+       [ OUTPUT FILTER ]                       |
| FINAL CLIENT | <==== | Evaluates for:        | <=============+
| RESPONSE     |       | - Severe Harms        |
+--------------+       | - Protected Code/Text |
                       | - PII Disclosures     |
                       +-----------------------+
```

### 4.1 Harm Categories & Evaluation Axes

| Guardrail Module | Monitored Risk Vectors | Configurable Thresholds |
| :--- | :--- | :--- |
| **Content Safety** | Hate, Self-Harm, Sexual, Violence | Low, Medium, High severity block levels |
| **Jailbreak Detection** | Adversarial prompt injections attempting to bypass system rules | Active / Inactive |
| **Protected Material (Text)** | Known copyrighted literary, news, or proprietary enterprise text | Block & notify |
| **Protected Material (Code)** | Public open-source code repositories requiring specific attribution licenses | Block or cite license source |
| **Groundedness Detection** | Hallucinated statements lacking semantic support in retrieved RAG context | Strictness threshold score |
| **PII Detection** | Social Security numbers, credit card data, email addresses, phone numbers | Redact or Block |

### 4.2 Intervention Points

* **Pre-Inference (Input Interception):** Evaluates user prompts before GPU compute is consumed. Malicious inputs are blocked immediately with an HTTP 400 content management exception, preventing token consumption and model corruption.
* **Post-Inference (Output Interception):** Audits candidate output tokens generated by the model. If a model generates policy-violating content despite passing the input filter, the output filter intercepts the response and returns a standardized refusal message.
* **Tool Interception (Bidirectional Tool Protection):** Evaluates payloads passed to and received from external MCP tools, functions, and web search connectors to neutralize indirect prompt injection attacks.

---

## 5. Portal Walkthrough: Configuring Custom Guardrails

1. **Inspect Existing Baseline:** Navigate to **Operate > Policies & Compliance** (or inspect model deployment details under **Build > Models**).
2. **Review Default V2 Policy:** Confirm standard medium-severity filters for Hate, Self-Harm, Sexual, and Violence.
3. **Create Custom Guardrail:**
   * Click **Create Guardrail**.
   * Define an operational name (e.g., `EnterpriseStrictCustomerSupport`).
   * Increase blocking sensitivity from **Medium** to **Low / Strict** for customer-facing production endpoints.
   * Enable **Protected Material for Code** and **Protected Material for Text**.
   * Enable **PII Detection** and set masking preferences.
4. **Attach to Deployments:** Bind the custom guardrail policy to target endpoints (e.g., `gpt-4.1`). Note that policy updates take approximately 10–15 minutes to propagate across physical gateway proxies.
5. **Verify in Split Playground:** Execute adversarial test prompts (e.g., mild self-harm, profanity, or illegal act planning) side-by-side to confirm the custom guardrail halts the request at the gateway level.

---

## 6. Summary & Verification Checklist

### 6.1 Key Takeaways

* **The Responsibility Lifecycle:** Execute Map, Measure, Mitigate, and Manage across all generative AI projects from initial architecture through ongoing production operations.
* **Defense-in-Depth:** Combine UX constraints, prompt engineering boundaries, Foundry safety guardrails, and aligned foundational models; never rely on system prompts alone.
* **Dual-Intervention Architecture:** Foundry Guardrails protect both ingress (preventing jailbreaks and saving compute) and egress (preventing harmful or ungrounded responses from reaching users).
* **Phased Rollouts:** Mitigate enterprise risk by releasing generative agents through phased, canary deployments with active telemetry logging.

### 6.2 Practical Verification Checklist

| Status | Verification Step | Expected Outcome |
| :---: | :--- | :--- |
| [ ] | AI Impact Assessment | Potential domain-specific harms, user abuse scenarios, and failure modes documented. |
| [ ] | UX Boundary Constraints | Client application enforces max token input lengths and bounded conversation turn limits. |
| [ ] | System Prompt Safety Terms | Explicit negative refusal boundaries defined in system instructions. |
| [ ] | Guardrail Severity Tuning | Custom guardrail provisioned with tuned severity thresholds (Low/Medium/High) matching risk tolerance. |
| [ ] | Protected Material Filtering | Guardrail blocks unauthorized regurgitation of copyrighted text and uncredited open-source code. |
| [ ] | Input Interception Test | Adversarial prompt injection halted at gateway prior to model invocation. |
| [ ] | Production Telemetry Logging | Content safety filter triggers logged in Azure Monitor for ongoing review. |
