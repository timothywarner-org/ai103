# AI-103 Episode 3: Develop a Generative AI Chat App with Microsoft Foundry

> **Measurable Learning Objective:** By the end of this guide, you will be able to configure model hyperparameters (temperature, max tokens, system prompts) in the Foundry Playground, select between the Azure OpenAI endpoint and the Foundry Project endpoint, contrast client-side state management in the ChatCompletions API with server-side threading in the Responses API, implement token-based Entra ID authentication using `DefaultAzureCredential`, and construct non-blocking asynchronous chat loops.

---

## 1. Playground Pre-Flight & Hyperparameter Tuning

Before writing client application code, architects must calibrate model inference parameters within the **Foundry Playground**:

```
+---------------------------------------------------------------------------------+
|                       INFERENCE HYPERPARAMETER CALIBRATION                      |
+---------------------------------------------------------------------------------+
|  PARAMETER    | MECHANISM & SCOPE               | ARCHITECTURAL RECOMMENDATION  |
+---------------+---------------------------------+-------------------------------+
|  Temperature  | Governs output randomness       | - 0.0 - 0.2: Deterministic,   |
|               | (probability distribution over  |   factual customer support.   |
|               | candidate tokens).              | - 0.7 - 1.0: Creative writing |
|               | Range: 0.0 to 2.0.              |   or open brainstorming.      |
+---------------+---------------------------------+-------------------------------+
|  Max Tokens   | Establishes hard ceiling on     | Cap strictly at target payload|
|               | tokens generated in response.   | size to prevent unbounded     |
|               |                                 | token depletion or runaways.  |
+---------------+---------------------------------+-------------------------------+
|  System       | Defines foundational behavioral | Inject non-negotiable role,   |
|  Instructions | contract and scope limits       | boundaries, tone, and refusal |
|               | before user turns are ingested. | policies.                     |
+---------------------------------------------------------------------------------+
```

---

## 2. Endpoint Topologies & Authentication Architecture

Microsoft Foundry exposes two primary architectural entry points:

```
                            FOUNDRY ACCESS TOPOLOGIES
                                        |
         +------------------------------+------------------------------+
         |                                                             |
         v                                                             v
[ AZURE OPENAI ENDPOINT ]                                  [ FOUNDRY PROJECT ENDPOINT ]
  * Format: <resource>.openai.azure.com/openai/v1             * Format: Standard Foundry Project URI
  * Target: Model-direct inference                            * Target: Integrated Agentic Platform
  * SDK: openai (OpenAI / AsyncOpenAI)                        * SDK: azure-ai-projects + openai
  * Scope: Single-turn or multi-turn chat loops               * Scope: Tools, Knowledge, MCP, Agents
  * Auth: Entra ID (preferred) or API Key                     * Auth: Pure Entra ID (Passwordless)
```

### 2.1 Passwordless Authentication: `DefaultAzureCredential`

* **Security Mandate:** API keys pose severe operational risks (accidental commits, absence of credential rotation, lack of fine-grained RBAC). Enterprise applications must use **Microsoft Entra ID**.
* **Credential Resolution Chain:** `DefaultAzureCredential` executes a progressive search across approximately 13 authentication mechanisms without code modifications:
  1. Environment variables (`AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_CLIENT_SECRET`)
  2. Workload Identity / Managed Identity (in Azure App Service, AKS, Container Apps)
  3. Developer tooling credentials (local Azure CLI session via `az login`, VS Code Azure account)
* **Bearer Token Provider Integration:**
  ```python
  from azure.identity import DefaultAzureCredential, get_bearer_token_provider
  from openai import OpenAI

  credential = DefaultAzureCredential()
  token_provider = get_bearer_token_provider(
      credential,
      "https://cognitiveservices.azure.com/.default"
  )

  client = OpenAI(
      base_url="https://<resource-name>.openai.azure.com/openai/v1",
      azure_ad_token_provider=token_provider
  )
  ```

---

## 3. Chat Architecture: ChatCompletions API vs. Responses API

LLMs are strictly **stateless**: they possess no native persistence between API calls. Conversational context requires explicit state management.

```
+---------------------------------------------------------------------------------+
|                       STATE MANAGEMENT ARCHITECTURAL PATTERNS                   |
+---------------------------------------------------------------------------------+
|  DIMENSION          | CHATCOMPLETIONS API           | RESPONSES API             |
+---------------------+-------------------------------+---------------------------+
|  State Ownership    | Client-side                   | Server-side (Threaded)    |
|  Payload Growth     | O(N) linear growth per turn   | O(1) constant payload size|
|  System Instruction | Formatted as a system message | Dedicated top-level       |
|                     | inside message array          | `instructions` parameter  |
|  Tracking Mechanism | Client stores full array of   | Client tracks single      |
|                     | role/content message dicts    | opaque `response_id` token|
|  Response Parsing   | `res.choices[0].message.content`| `res.output_text`       |
+---------------------------------------------------------------------------------+
```

### 3.1 ChatCompletions API Mechanics (Client-Side State)

```
Turn 1: Client -> [System, User1]                       -> Server returns Assistant1
Turn 2: Client -> [System, User1, Assistant1, User2]     -> Server returns Assistant2
Turn 3: Client -> [System, User1, Assistant1, User2, Assistant2, User3] -> ...
```

* **Client Responsibility:** The application maintains the message list and resends the entire conversational transcript on every turn.
* **Economic Impact:** Input token consumption grows linearly, exhausting context windows and compounding per-turn latency and cost.

### 3.2 Responses API Mechanics (Server-Side State)

```
Turn 1: Client -> (Instructions, Input1, previous_response_id=None) -> Server stores thread, returns (Output1, ID_A)
Turn 2: Client -> (Instructions, Input2, previous_response_id=ID_A) -> Server stores thread, returns (Output2, ID_B)
Turn 3: Client -> (Instructions, Input3, previous_response_id=ID_B) -> Server stores thread, returns (Output3, ID_C)
```

* **Client Responsibility:** The client tracks only the most recent `response.id`.
* **Network & Token Efficiency:** The network payload remains bounded to the immediate user message and the reference pointer.

---

## 4. Implementation Walkthrough

### 4.1 Synchronous Chat Loop with Responses API

```python
import os
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

# 1. Initialize Entra ID token provider
credential = DefaultAzureCredential()
token_provider = get_bearer_token_provider(
    credential,
    "https://cognitiveservices.azure.com/.default"
)

# 2. Instantiate OpenAI client targeting Azure endpoint
client = OpenAI(
    base_url=os.environ["AZURE_OPENAI_ENDPOINT"], # e.g., https://<res>.openai.azure.com/openai/v1
    azure_ad_token_provider=token_provider
)

# 3. State variable tracking server-side conversation pointer
last_response_id = None
model_deployment = "gpt-4.1"
system_instructions = "You are a professional customer support agent for Contoso."

# 4. Interactive conversation loop
while True:
    user_input = input("User > ")
    if user_input.lower() in ["quit", "exit"]:
        break

    # Execute request with previous response link
    response = client.responses.create(
        model=model_deployment,
        instructions=system_instructions,
        input=user_input,
        previous_response_id=last_response_id
    )

    # Capture output text and update state pointer
    print(f"Agent > {response.output_text}\n")
    last_response_id = response.id
```

### 4.2 Non-Blocking Asynchronous Execution (`AsyncOpenAI`)

* **Concurrency Requirement:** Production services executing concurrent I/O operations (fetching database records, querying search indexes, communicating with external MCP servers) must not block thread execution during model inference.
* **Async Implementation:**
  ```python
  import asyncio
  import os
  from azure.identity import DefaultAzureCredential, get_bearer_token_provider
  from openai import AsyncOpenAI

  async def main():
      credential = DefaultAzureCredential()
      token_provider = get_bearer_token_provider(
          credential,
          "https://cognitiveservices.azure.com/.default"
      )

      client = AsyncOpenAI(
          base_url=os.environ["AZURE_OPENAI_ENDPOINT"],
          azure_ad_token_provider=token_provider
      )

      last_response_id = None

      while True:
          user_input = input("User > ")
          if user_input.lower() in ["quit", "exit"]:
              break

          response = await client.responses.create(
              model="gpt-4.1",
              instructions="You are an enterprise AI assistant.",
              input=user_input,
              previous_response_id=last_response_id
          )

          print(f"Agent > {response.output_text}\n")
          last_response_id = response.id

  if __name__ == "__main__":
      asyncio.run(main())
  ```

---

## 5. Summary & Verification Checklist

### 5.1 Key Takeaways

* **Hyperparameter Control:** Establish temperature baselines (low for factual/deterministic apps) and set strict `max_tokens` ceilings to enforce predictable consumption.
* **Identity Over Keys:** Standardize on Microsoft Entra ID via `DefaultAzureCredential` and `get_bearer_token_provider` across local and deployed cloud environments.
* **API Modernization:** Prefer the **Responses API** over the classical **ChatCompletions API** for conversational applications to eliminate client-side message array maintenance and reduce request payload sizes.
* **Asynchronous Scalability:** Use `AsyncOpenAI` with `await` in web services and multi-agent runtimes to guarantee non-blocking I/O.

### 5.2 Practical Verification Checklist

| Status | Verification Step | Expected Outcome |
| :---: | :--- | :--- |
| [ ] | Calibrate Playground Settings | Verified temperature (e.g., 0.2) and configured conservative `max_tokens` ceiling. |
| [ ] | Configure Entra ID RBAC | Developer identity assigned `Cognitive Services OpenAI User` role on Foundry resource. |
| [ ] | Resolve Credentials Locally | `DefaultAzureCredential` successfully acquires bearer token from active Azure CLI session (`az login`). |
| [ ] | Validate Responses API Call | Client executes `client.responses.create()` and extracts string from `response.output_text`. |
| [ ] | Validate Thread Persistence | Multi-turn test confirms model resolves ambiguous pronouns (e.g., `"how does it compare?"`) via `previous_response_id`. |
| [ ] | Async Non-Blocking Test | Python script executes `AsyncOpenAI` loop cleanly inside `asyncio.run()`. |
