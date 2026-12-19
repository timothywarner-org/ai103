# AI-103 Episode 5: Optimize Generative AI Model Performance with Microsoft Foundry

> **Measurable Learning Objective:** By the end of this guide, you will be able to evaluate model performance trade-offs using the Optimization Decision Matrix, apply prompt engineering techniques (system boundaries, templates, few-shot, chain-of-thought), determine architectural thresholds for Retrieval-Augmented Generation (RAG) vs. Fine-Tuning, prepare JSONL training corpora for Supervised Fine-Tuning (SFT), and validate domain-adapted models using Developer tier deployments.

---

## 1. The Optimization Problem Space

Model performance failures in enterprise applications stem from two root causes:

```
                          ROOT CAUSES OF MODEL DEFICITS
                                        |
         +------------------------------+------------------------------+
         |                                                             |
         v                                                             v
[ LACK OF CONTEXTUAL KNOWLEDGE ]                              [ BEHAVIORAL / STYLISTIC DEFICIT ]
  * Problem: Model lacks proprietary data,                     * Problem: Model possesses knowledge,
    real-time status, or post-cutoff events.                     but tone, format, or syntax deviates.
  * Symptom: Hallucinated policies, fabricated inventory.      * Symptom: Generic voice, ignoring schemas.
  * Architectural Solution: RAG / Vector Stores.               * Architectural Solution: Prompting / Fine-Tuning.
```

---

## 2. The Optimization Decision Matrix

Engineering teams must systematically progress through optimization tiers from lowest cost/complexity to highest:

```
+---------------------------------------------------------------------------------+
|                       FOUNDRY OPTIMIZATION DECISION MATRIX                      |
+---------------------------------------------------------------------------------+
|  TECHNIQUE            | PRIMARY PURPOSE           | COST / EFFORT | PERSISTENCE |
+-----------------------+---------------------------+---------------+-------------+
|  Prompt Engineering   | Guide behavior, boundaries| Lowest        | Ephemeral   |
|                       | and few-shot formatting   | (Minutes)     | (Per prompt)|
+-----------------------+---------------------------+---------------+-------------+
|  Retrieval-Augmented  | Ground outputs in external| Medium        | Dynamic     |
|  Generation (RAG)     | enterprise knowledge bases| (Hours)       | (Vector DB) |
+-----------------------+---------------------------+---------------+-------------+
|  Supervised           | Permanently adapt style,  | High          | Permanent   |
|  Fine-Tuning (SFT)    | domain tone, and syntax   | (Days/Compute)| (New weights|
+-----------------------+---------------------------+---------------+-------------+
|  Hybrid (RAG + SFT)   | Domain persona querying   | Highest       | Composite   |
|                       | live proprietary data     | (Ongoing)     |             |
+---------------------------------------------------------------------------------+
```

💡 **Enterprise Anti-Pattern:** Never attempt to teach a foundational model new enterprise facts via fine-tuning. Fine-tuning models on static knowledge is computationally expensive, prone to catastrophic forgetting, and immediately obsolete upon data updates. **Use RAG for Knowledge; use Fine-Tuning for Behavior.**

---

## 3. Tier 1: Advanced Prompt Engineering Patterns

Prompt engineering is the mandatory first line of intervention:

### 3.1 Structural System Instructions & Boundary Enforcement
```text
You are an AI travel concierge for Margie's Travel.
PRIMARY OBJECTIVES:
- Assist customers with destination planning and activity discovery.
OPERATIONAL BOUNDARIES:
- NEVER recommend specific hotels, airlines, car rentals, or restaurants.
- Always conclude responses with an engaging, open-ended question to maintain conversational momentum.
```

### 3.2 Explicit Output Templating
Enforces strict downstream parsing without relying on probabilistic prose:
```text
When recommending an itinerary destination, format your response strictly as follows:
Destination: <City, Country>
Primary Attraction: <Attraction Name>
Ideal Duration: <Number of Days>
Target Season: <Spring | Summer | Autumn | Winter>
```

### 3.3 Chain-of-Thought (CoT) Decomposition
Forces intermediate autoregressive reasoning steps before returning conclusions:
```text
Which travel package is optimal for a family of four with toddlers?
Think step-by-step:
1. Analyze flight duration and airport transfer complexity.
2. Evaluate hotel amenities specifically for toddler safety and childcare.
3. Compare total cost against family budget tiers.
4. Conclude with recommended package.
```

### 3.4 Few-Shot In-Context Learning
Supplies high-signal exemplars to calibrate classification or tone:
```text
Classify customer incoming queries into categories:
User: Can I reschedule my flight to Tuesday?
Category: Booking_Modification

User: Does your London package include breakfast?
Category: Package_Inquiry

User: My luggage was lost in transit.
Category: Claims_Escalation
```

---

## 4. Tier 2: Retrieval-Augmented Generation (RAG) Architecture

When enterprise knowledge exceeds context window boundaries (e.g., thousands of policy pages, real-time catalogs), RAG dynamically injects precise semantic chunks:

```
+------------------+         +------------------+         +-------------------+
| USER QUERY       | ------> | EMBEDDING MODEL  | ------> | VECTOR SEARCH DB  |
| "Where can I     |         | (Convert query to|         | (Cosine similarity|
|  stay in Rome?"  |         |  numerical vector)         |  top-k retrieval) |
+------------------+         +------------------+         +-------------------+
                                                                    |
                                                                    v
+------------------+         +------------------+         +-------------------+
| GROUNDED ANSWER  | <------ | FOUNDRY MODEL    | <------ | AUGMENTED PROMPT  |
| "Based on policy,|         | (Generative      |         | (User Query +     |
|  Hotel Raphael..."         |  synthesis)      |         |  Retrieved Chunks)|
+------------------+         +------------------+         +-------------------+
```

* **Core Operational Benefit:** Updating enterprise knowledge requires updating files in the vector store index; zero model retraining or redeployment is necessary.

---

## 5. Tier 3: Supervised Fine-Tuning (SFT) Deep Dive

### 5.1 Training Data Preparation: JSONL Format

Foundry fine-tuning requires structured JSON Lines (`.jsonl`) files where each record represents a multi-turn conversation:

```json
{"messages": [{"role": "system", "content": "You are a bubbly, enthusiastic travel concierge."}, {"role": "user", "content": "What's a must-see in Paris?"}, {"role": "assistant", "content": "Ooh la la! You simply must twirl around the Eiffel Tower and snap a chic selfie! Which neighborhood are you exploring next?"}]}
{"messages": [{"role": "system", "content": "You are a bubbly, enthusiastic travel concierge."}, {"role": "user", "content": "I love Roman history."}, {"role": "assistant", "content": "A history buff, eh?! You will absolutely swoon over the Colosseum and Roman Forum! Are you ready to walk where gladiators fought?"}]}
```

### 5.2 Portal Fine-Tuning Pipeline Step-by-Step

```
+-------------------------------------------------------------------------------+
|                       FOUNDRY FINE-TUNING PIPELINE                            |
+-------------------------------------------------------------------------------+
|  1. Region Verification    | Confirm Foundry Project is provisioned in a      |
|                            | training-eligible region (e.g., North Central US)|
+----------------------------+--------------------------------------------------+
|  2. Model Catalog Selection| Select fine-tunable base model (e.g., GPT-4.1)   |
+----------------------------+--------------------------------------------------+
|  3. Customization Method   | Select Supervised Fine-Tuning (SFT) or           |
|                            | Direct Preference Optimization (DPO)             |
+----------------------------+--------------------------------------------------+
|  4. Dataset Upload         | Ingest validated JSONL training & validation sets|
+----------------------------+--------------------------------------------------+
|  5. Training Job Execution | Monitor loss curves during hyperparameter run    |
+----------------------------+--------------------------------------------------+
|  6. Validation Deployment  | Deploy weights to Developer Tier for testing     |
+-------------------------------------------------------------------------------+
```

### 5.3 Comparative Output Analysis: Base vs. Fine-Tuned

| User Prompt | Base Prompt-Engineered Model | Supervised Fine-Tuned Model |
| :--- | :--- | :--- |
| `"Where in Rome should I stay?"` | *"Rome features several popular districts such as Trastevere and Centro Storico. What type of accommodation do you prefer?"* (Stoic, standard assistant tone) | *"Rome is bursting with charming neighborhoods! From bohemian Trastevere to historic Centro Storico, you'll be enchanted! Which vibe calls to you?!"* (Adopts target persona natively) |
| `"I am mostly there for the food."` | *"Trastevere offers numerous traditional trattorias within walking distance of central attractions."* | *"A true foodie, huh?! You will devour Trastevere's pasta scene! Ready to embark on a culinary adventure?!"* (Consistent stylistic syntax) |

---

## 6. Summary & Verification Checklist

### 6.1 Key Takeaways

* **System Messages:** Define the immutable operational baseline, behavioral constraints, and conversational objectives for every prompt.
* **RAG Trigger Threshold:** Transition from prompt engineering to RAG as soon as contextual data volume exceeds what can be reliably and cost-effectively injected into instructions.
* **Fine-Tuning Scope:** Reserve fine-tuning exclusively for behavioral tone, domain-specific stylistic syntax, and specialized output structures—never for enterprise knowledge injection.
* **Developer Tier Deployments:** Validate newly fine-tuned models on Developer consumption endpoints to verify qualitative behavior prior to provisioning dedicated PTU capacity.

### 6.2 Practical Verification Checklist

| Status | Verification Step | Expected Outcome |
| :---: | :--- | :--- |
| [ ] | Formulate Negative Constraints | System prompt explicitly declares prohibited actions (e.g., `"NEVER provide hotel recommendations"`). |
| [ ] | Enforce Output Templates | Prompt defines field schema; model strictly formats output into designated keys. |
| [ ] | Verify RAG Architecture Need | Knowledge requirement audited; datasets exceeding prompt limits routed to File Search vector stores. |
| [ ] | Audit Fine-Tuning Dataset | Training JSONL file contains valid `system`, `user`, and `assistant` message arrays. |
| [ ] | Regional Capability Verification | Target Foundry project verified in a region supporting model customization (e.g., North Central US). |
| [ ] | Developer Tier Deployment | Fine-tuned model deployed and tested in Playground side-by-side against baseline weights. |
