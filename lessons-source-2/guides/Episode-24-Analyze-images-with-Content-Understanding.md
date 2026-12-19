# AI-103 Episode 24: Analyze Images with Content Understanding

> **Measurable Learning Objective:** By the end of this guide, you will be able to navigate the Azure Content Understanding Studio (`contentunderstanding.ai.azure.com`), provision underlying Azure Storage containers for project persistence, design custom extraction schemas (descriptions, typed tag arrays), compile custom image Analyzers, and extract structured JSON metadata programmatically via the `azure-ai-contentunderstanding` Python SDK.

---

## 1. Purpose-Built Multi-Modal Extraction vs. Raw LLM Vision

While foundational vision models (Episode 22) can converse about images, enterprise workloads requiring batch extraction over millions of product catalogs, satellite frames, or inspection photos face severe cost and latency barriers:

```
+---------------------------------------------------------------------------------+
|                       CONTENT UNDERSTANDING VS. GENERAL LLM PROMPTING           |
+---------------------------------------------------------------------------------+
|  DIMENSION          | AZURE CONTENT UNDERSTANDING   | GENERAL VISION LLM CHAT   |
+---------------------+-------------------------------+---------------------------+
|  Operational Role   | High-throughput structured    | Conversational, ad-hoc    |
|                     | field & schema extraction     | visual question answering |
+---------------------+-------------------------------+---------------------------+
|  Output Schema      | Guaranteed strict data typing | Probabilistic JSON text   |
|  Enforcement        | (Strings, Numbers, Lists)     | requiring prompt parsing  |
+---------------------+-------------------------------+---------------------------+
|  Economic Scale     | Cost-effective per-asset      | Consumes thousands of     |
|                     | extraction billing            | input/output vision tokens|
+---------------------+-------------------------------+---------------------------+
|  IDE / Tooling      | Dedicated Content             | Foundry Model Playground  |
|                     | Understanding Studio          | (`ai.azure.com`)          |
+---------------------------------------------------------------------------------+
```

---

## 2. Platform Architecture: Content Understanding Studio

```
+-------------------------------------------------------------------------------+
|  CONTENT UNDERSTANDING STUDIO (`contentunderstanding.ai.azure.com`)           |
+-------------------------------------------------------------------------------+
                                    |
                                    +-- Requires Azure Blob Storage Account (Project State)
                                    +-- Links to Microsoft Foundry Resource Container
                                    |
                                    v
+-------------------------------------------------------------------------------+
|  CUSTOM ANALYZER COMPILATION ENGINE                                           |
|  - Define Schema: `description` (string), `tags` (list[string])              |
|  - Upload Sample Reference Images (e.g., wildlife photos, inventory SKUs)     |
|  - Generates compiled, versioned Analyzer ID (e.g., `image-classifier-v1`)   |
+-------------------------------------------------------------------------------+
                                    |
                                    v
+-------------------------------------------------------------------------------+
|  RUNTIME CLIENT SDK INGESTION (`client.begin_analyze()`)                      |
|  - Input: Raw image bytes                                                     |
|  - Output: Deterministic typed JSON fields                                    |
+-------------------------------------------------------------------------------+
```

---

## 3. Schema Design & Analyzer Compilation

1. **Access Studio:** Navigate to `https://contentunderstanding.ai.azure.com`.
2. **Attach Storage Account:** Point the studio workspace to an existing Azure Storage Account and container.
3. **Configure Model Bindings:** When prompted, allow Content Understanding to auto-deploy its required foundational inference and embedding models.
4. **Define Extraction Fields:**
   * `description`: Type `String` (semantic narrative describing scene composition, lighting, and primary subjects).
   * `tags`: Type `List of Strings` (categorization keywords for search indexing).
5. **Compile Analyzer:** Click **Build Analyzer** and assign a permanent identifier (e.g., `wildlife-analyzer`).

---

## 4. Implementation Walkthrough: Programmatic Extraction Pipeline

```python
import os
from azure.identity import DefaultAzureCredential
from azure.ai.contentunderstanding import ContentUnderstandingClient

# 1. Initialize Client
endpoint = os.environ["AZURE_CONTENT_UNDERSTANDING_ENDPOINT"] # https://<res>.services.ai.azure.com
credential = DefaultAzureCredential()
client = ContentUnderstandingClient(endpoint=endpoint, credential=credential)

# 2. Ingest Target Image Bytes
image_path = "inventory/giraffe_savannah.jpg"
with open(image_path, "rb") as f:
    image_bytes = f.read()

# 3. Execute Analysis Poller against Compiled Analyzer
analyzer_id = "wildlife-analyzer"
print(f"[Dispatching {image_path} to Analyzer '{analyzer_id}'...]")

poller = client.begin_analyze(
    analyzer_id=analyzer_id,
    file=image_bytes
)

# Wait for extraction completion
result = poller.result()

# 4. Extract Typed JSON Output Fields
content_item = result.contents[0]
description_field = content_item.fields.get("description").value
tags_field = content_item.fields.get("tags").value

print("\n--- Extracted Structured Fields ---")
print(f"Description:\n{description_field}\n")

print("Tags:")
for tag_item in tags_field:
    print(f" - {tag_item.value}")
```

---

## 5. Summary & Verification Checklist

### 5.1 Key Takeaways

* **Structured Ingestion at Scale:** Content Understanding extracts normalized, schema-validated metadata from images without hand-crafted prompt formatting.
* **Studio Separation:** Design, test, and compile schemas inside the dedicated **Content Understanding Studio** (`contentunderstanding.ai.azure.com`).
* **Persistent Storage Binding:** Every Content Understanding project requires an Azure Blob Storage container to persist analyzer definitions and reference training samples.
* **Asynchronous Polling Pattern:** Invocations use `begin_analyze()`, returning a poller object that resolves to typed JSON extraction fields.

### 5.2 Practical Verification Checklist

| Status | Verification Step | Expected Outcome |
| :---: | :--- | :--- |
| [ ] | Provision Project Storage | Dedicated Azure Blob Storage account and container linked to Content Understanding. |
| [ ] | Author Schema Fields | Defined typed fields (`description: string`, `tags: list[string]`). |
| [ ] | Compile Named Analyzer | Studio successfully builds and issues an active `analyzer_id`. |
| [ ] | Authenticate SDK Client | `ContentUnderstandingClient` connects via Entra ID credentials. |
| [ ] | Execute `begin_analyze` | Poller resolves without HTTP errors and returns populated `contents` array. |
| [ ] | Parse Typed Properties | Script successfully iterates through extracted tag lists and prints string descriptions. |
