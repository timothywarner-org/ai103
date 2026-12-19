# AI-103 Episode 4: Develop Generative AI Apps That Use Tools

> **Measurable Learning Objective:** By the end of this guide, you will be able to configure and invoke native Microsoft Foundry tools (Code Interpreter, Web Search, File Search) via the Responses API, build and populate server-side vector stores for document grounding, and implement the multi-turn execution loop for custom function calling.

---

## 1. Architectural Need: Extending the Frontier Brain

* **The Static Model Boundary:**
  * **Training Cutoff:** Foundational model weights are immutable post-training; models possess zero awareness of post-cutoff events or real-time context.
  * **Enterprise Blindness:** Pre-trained models lack access to proprietary company data, internal APIs, and live transactional state.
  * **Probabilistic Computation Deficit:** Autoregressive models predict probable token sequences; they cannot reliably perform complex arithmetic, quantitative data analysis, or strict logical deductions.
* **The Role of Tools:** Tools bridge the non-deterministic reasoning engine ("the brain") with deterministic execution layers ("the arms and legs").

```
+---------------------------------------------------------------------------------+
|                         FOUNDRY COMMON TOOLS TAXONOMY                           |
+---------------------------------------------------------------------------------+
|  TOOL NAME          | OPERATIONAL CAPABILITY         | PRIMARY USE CASE         |
+---------------------+--------------------------------+--------------------------+
|  Code Interpreter   | Secure, sandboxed code         | Complex mathematics,     |
|                     | generation and execution       | statistical data analysis|
+---------------------+--------------------------------+--------------------------+
|  Web Search         | Live real-time internet search | Recent news, external    |
|                     | and information retrieval      | documentation, live dates|
+---------------------+--------------------------------+--------------------------+
|  File Search        | Managed RAG pipeline over      | Private enterprise policy|
|                     | uploaded documents             | documents, internal FAQs |
+---------------------+--------------------------------+--------------------------+
|  Function Calling   | Schema-driven client API       | Transactional mutations, |
|                     | invocation on behalf of model  | internal microservices   |
+---------------------------------------------------------------------------------+
```

---

## 2. Built-in Tools: Code Interpreter and Web Search

### 2.1 Code Interpreter (`type: "code_interpreter"`)

* **Mechanism:** Rather than allowing the LLM to hallucinate calculations, the model generates Python code, executes it inside a secure, sandboxed container, and reasons over the stdout/stderr output.
* **API Ingestion:**
  ```python
  response = client.responses.create(
      model="gpt-4.1",
      instructions="Perform statistical regression over provided financial data.",
      input="Calculate standard deviation and mean for the Q3 portfolio returns.",
      tools=[{"type": "code_interpreter"}]
  )
  ```

### 2.2 Web Search (`type: "web_search"`)

* **Mechanism:** Model detects temporal dependency or missing public knowledge, synthesizes targeted search queries, crawls live Bing/web results, and summarizes citations into its answer.
* **API Ingestion:**
  ```python
  response = client.responses.create(
      model="gpt-4.1",
      instructions="You are an event concierge assistant.",
      input="List top conferences in San Francisco scheduled for next month.",
      tools=[{"type": "web_search"}]
  )
  ```

---

## 3. File Search & Managed Vector Store Architecture

Retrieval-Augmented Generation (RAG) grounds model outputs in proprietary documents without requiring expensive fine-tuning.

```
+---------------------------------------------------------------------------------------+
|                       MANAGED FILE SEARCH / RAG INGESTION PIPELINE                    |
+---------------------------------------------------------------------------------------+
|  1. Ingestion: Raw Documents (PDF, DOCX, TXT)                                         |
|     |                                                                                 |
|     v                                                                                 |
|  2. Vector Store Provisioning: client.vector_stores.create(name="travel_brochures")    |
|     |                                                                                 |
|     v                                                                                 |
|  3. Automated Chunking & Embedding: client.vector_stores.file_batches.upload_and_poll()|
|     - Parses text and splits into deterministic semantic token chunks                 |
|     - Generates high-dimensional vector embeddings                                    |
+-------------------------------------------+-------------------------------------------+
                                            |
                                            v
+---------------------------------------------------------------------------------------+
|                       QUERY-TIME RETRIEVAL & SYNTHESIS LOOP                           |
+---------------------------------------------------------------------------------------+
|  4. User Prompt: "What hotels does Margie's Travel offer in San Francisco?"           |
|     |                                                                                 |
|     v                                                                                 |
|  5. Semantic Vector Search: Cosine similarity matches against vector store chunks     |
|     |                                                                                 |
|     v                                                                                 |
|  6. Augmented Context Generation: Relevant chunks injected into LLM context window    |
|     |                                                                                 |
|     v                                                                                 |
|  7. Deterministic Grounded Output: Model cites "Lombard Hotel" and "Wharf Hotel"       |
+---------------------------------------------------------------------------------------+
```

### 3.1 Implementation Code

```python
from openai import OpenAI

client = OpenAI(...)

# 1. Create a managed vector store container
vector_store = client.vector_stores.create(name="travel_brochures")

# 2. Upload and batch-process enterprise documents
with open("brochures/San_Francisco.pdf", "rb") as file_stream:
    file_batch = client.vector_stores.file_batches.upload_and_poll(
        vector_store_id=vector_store.id,
        files=[file_stream]
    )

# 3. Bind vector store to File Search tool in Responses API
response = client.responses.create(
    model="gpt-4.1",
    instructions="You are a travel advisor. Recommend ONLY options found in uploaded brochures.",
    input="What hotels do you offer in San Francisco?",
    tools=[
        {
            "type": "file_search",
            "vector_store_ids": [vector_store.id]
        }
    ]
)

print(response.output_text)
```

---

## 4. Custom Function Calling Workflow

When the model must interact with custom applications, internal microservices, or proprietary databases, architects define **Function Tools**.

```
+---------------+                    +---------------+                    +---------------+
| CLIENT APP    |                    | FOUNDRY MODEL |                    | LOCAL BACKEND |
+---------------+                    +---------------+                    +---------------+
        |                                    |                                    |
        | 1. Submit Prompt + Tool Schemas    |                                    |
        |----------------------------------->|                                    |
        |                                    | 2. Model decides tool is needed    |
        |                                    |    and emits structured call       |
        | 3. Returns `function_call` payload |                                    |
        |<-----------------------------------|                                    |
        |                                                                         |
        | 4. Client intercepts call and executes local Python function            |
        |------------------------------------------------------------------------>|
        |                                                                         |
        | 5. Returns deterministic execution result                               |
        |<------------------------------------------------------------------------|
        |                                    |                                    |
        | 6. Sends tool result back to model |                                    |
        |----------------------------------->|                                    |
        |                                    | 7. Synthesizes natural language    |
        |                                    |    answer incorporating data       |
        | 8. Final Grounded Output           |                                    |
        |<-----------------------------------|                                    |
```

### 4.1 Step-by-Step Execution Sequence

1. **Define Local Function:** Write standard application logic (e.g., `get_current_time(timezone)` or `query_order_status(order_id)`).
2. **Register Tool Schema:** Define JSON schema containing the function name, clear semantic description, and parameter types.
   * ⚠️ **Design Principle:** The model selects functions based almost entirely on the **description**. Descriptions must be unambiguous, stating explicit preconditions and return structures.
3. **Model Dispatch Check:** When calling `responses.create()`, inspect whether output type is a standard text completion or a `function_call`.
4. **Local Execution:** If `function_call` is emitted, parse arguments, invoke the local Python handler, and capture the output.
5. **Final Synthesis:** Pass the function result back to the model in the continuation turn to generate the final user response.

---

## 5. Summary & Verification Checklist

### 5.1 Key Takeaways

* **Extending Models:** Native Foundry tools remove foundational training cutoff limitations and resolve the model's inability to perform precise arithmetic.
* **Deterministic Computation:** Use **Code Interpreter** to execute dynamically generated Python code in a sandbox when dealing with math, charts, and data analysis.
* **Enterprise Grounding:** Use **File Search** with managed vector stores to automate document parsing, chunking, embedding generation, and cosine retrieval without maintaining external vector databases.
* **Client Function Execution:** Foundational models never execute local code directly; they emit structured function call requests that client applications validate, execute, and return.

### 5.2 Practical Verification Checklist

| Status | Verification Step | Expected Outcome |
| :---: | :--- | :--- |
| [ ] | Configure Web Search | Model responds to queries requiring live information using `tools=[{"type": "web_search"}]`. |
| [ ] | Vector Store Creation | `client.vector_stores.create()` successfully provisions a vector store and returns an ID. |
| [ ] | Batch Document Upload | `file_batches.upload_and_poll()` successfully indexes local PDFs into vector store. |
| [ ] | File Search Validation | Model query retrieves and cites specific facts from uploaded brochures (e.g., Lombard Hotel). |
| [ ] | Function Schema Quality | Custom function schema includes explicit, unambiguous descriptions for model selection. |
| [ ] | Function Dispatch Loop | Application successfully intercepts model tool call, executes local function, and returns output. |
