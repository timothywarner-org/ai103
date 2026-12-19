# AI-103 Episode 26: Create a Knowledge Mining Solution with Azure AI Search

> **Measurable Learning Objective:** By the end of this guide, you will be able to architect an end-to-end Azure AI Search ingestion pipeline (Data Source, Document Cracking, AI Skillset, Indexer, and Search Index), configure index field attributes (searchable, filterable, sortable, facetable, retrievable), persist enriched table and object projections into a Knowledge Store, and configure Multimodal RAG with image verbalization to power autonomous Foundry agents.

---

## 1. Architectural Role: The Backbone of Enterprise RAG

* **The Scaling Cliff:** While local vector search tools handle dozens of files, enterprise knowledge mining must ingest, enrich, index, and retrieve across millions of heterogeneous documents (PDFs, Word docs, raw text, and embedded media).
* **Azure AI Search:** Operates as Microsoft Azure’s primary enterprise search and knowledge mining engine, delivering hybrid keyword (BM25), vector similarity, and semantic re-ranking.

---

## 2. Ingestion Pipeline Architecture: From Raw Blobs to Enriched Index

```
+---------------------------------------------------------------------------------+
|                       AZURE AI SEARCH INGESTION PIPELINE                        |
+---------------------------------------------------------------------------------+
|  STAGE                | COMPONENT ROLE                 | OPERATIONAL DETAILS    |
+-----------------------+--------------------------------+------------------------+
|  1. Data Source       | Origin Repository Connection   | Azure Blob Storage,    |
|                       |                                | Azure SQL, Cosmos DB   |
+-----------------------+--------------------------------+------------------------+
|  2. Document Cracking | Physical Document Decomposition| Extracts raw text,     |
|                       |                                | layout, and images     |
+-----------------------+--------------------------------+------------------------+
|  3. AI Enrichment     | Cognitive Skill Execution      | NER, Language, OCR,    |
|     Skillset          |                                | Image Captioning       |
+-----------------------+--------------------------------+------------------------+
|  4. Indexer Engine    | Crawling & Scheduling Driver   | Executes extraction &  |
|                       |                                | writes to target index |
+-----------------------+--------------------------------+------------------------+
|  5. Target Index      | Queryable Inverted & Vector    | Bounded schema with    |
|                       | Search Engine                  | typed field attributes |
+-----------------------+--------------------------------+------------------------+
|  6. Knowledge Store   | Long-term Unstructured Storage | Table, Object, & File  |
|                       | of Extracted Artifacts         | projections in Blob DB |
+---------------------------------------------------------------------------------+
```

```
                          INGESTION ENRICHMENT FLOW
                                     |
[ AZURE BLOB STORAGE (PDFs / Scans) ]
                 |
                 v
+-----------------------------------------------------------------------+
|  INDEXER & DOCUMENT CRACKING                                          |
|  - Reads binary files; strips container metadata                      |
|  - Separates textual streams from embedded raster images             |
+-----------------------------------------------------------------------+
                 |
                 v
+-----------------------------------------------------------------------+
|  AI ENRICHMENT SKILLSET                                               |
|  - Built-In Skills: Named Entity Recognition, Key Phrases, OCR        |
|  - Image Verbalization (GPT-4.1-mini describes photos in text)        |
|  - Vectorization (text-embedding-3-large generates 3072-d vectors)   |
|  - Custom Web API Skills (Azure Functions for business logic)         |
+-----------------------------------------------------------------------+
                 |
         +-------+-------------------------------+
         |                                       |
         v                                       v
+----------------------------------+   +----------------------------------+
|  SEARCH INDEX                    |   |  KNOWLEDGE STORE                 |
|  - Text & Vector Inverted Index  |   |  - Table Projections (Entities)  |
|  - Fast sub-second RAG retrieval |   |  - Extracted Images & Diagrams   |
+----------------------------------+   +----------------------------------+
```

---

## 3. Index Field Attribute Configuration Matrix

Every field defined within an Azure AI Search index schema requires explicit operational flags:

```
+---------------------------------------------------------------------------------+
|                       INDEX FIELD ATTRIBUTES MATRIX                             |
+---------------------------------------------------------------------------------+
|  ATTRIBUTE     | PURPOSE IN SEARCH QUERY             | TYPICAL FIELD ASSIGNMENT |
+----------------+-------------------------------------+--------------------------+
|  `key`         | Primary unique record identifier    | `document_id`, `url_hash`|
+----------------+-------------------------------------+--------------------------+
|  `searchable`  | Full-text searchable using lexical  | `content`, `summary`,    |
|                | analyzers and tokenization          | `transcription`          |
+----------------+-------------------------------------+--------------------------+
|  `filterable`  | Matchable via exact OData boolean   | `category`, `author`,    |
|                | filter predicates (`$filter=...`)   | `department`, `language` |
+----------------+-------------------------------------+--------------------------+
|  `sortable`    | Deterministic ascending/descending  | `created_date`, `price`, |
|                | ordering (`$orderby=...`)           | `file_size`              |
+----------------+-------------------------------------+--------------------------+
|  `facetable`   | Aggregated category counts for UI   | `tags`, `brand`,         |
|                | navigation filters                  | `location_city`          |
+----------------+-------------------------------------+--------------------------+
|  `retrievable` | Included in returned search payload | Fields visible to client |
|                | (`$select=...`)                     | (Can be false for keys)  |
+---------------------------------------------------------------------------------+
```

💡 **Performance Tip:** Do not mark large text bodies (e.g., raw page content) as `sortable` or `facetable`. These operations consume significant memory and will cause indexing performance degradation.

---

## 4. Multimodal RAG with Image Verbalization

* **The Dark Data Problem:** Traditional RAG ignores images, graphs, and architecture diagrams embedded within enterprise PDFs.
* **The Image Verbalization Pipeline:**
  1. The Indexer cracks the PDF and extracts raw image assets.
  2. An AI Skill dispatches image bytes to a multimodal vision model (e.g., `gpt-4.1-mini`).
  3. The vision model generates a detailed textual caption (e.g., *"Photograph of the triangular Transamerica Pyramid tower in downtown San Francisco"*).
  4. An embedding skill vectorizes the generated description alongside the document text.
  5. **Outcome:** A user asking *"Show me documents containing pyramids"* discovers the San Francisco brochure even when the source document text never mentions the word "pyramid"!

---

## 5. Implementation Walkthrough: Querying via Python SDK

```python
import os
from azure.identity import DefaultAzureCredential
from azure.search.documents import SearchClient
from azure.search.documents.models import VectorizableTextQuery

# 1. Initialize Search Client with Entra ID
endpoint = os.environ["AZURE_SEARCH_ENDPOINT"] # https://<res>.search.windows.net
index_name = "margies-travel-documents"
credential = DefaultAzureCredential()

search_client = SearchClient(
    endpoint=endpoint,
    index_name=index_name,
    credential=credential
)

# 2. Hybrid Search Query: Keyword Match + Vector Query
user_query = "historic boutique hotels in downtown New York"

vector_query = VectorizableTextQuery(
    text=user_query,
    k_nearest_neighbors=3,
    fields="content_vector"
)

results = search_client.search(
    search_text=user_query,
    vector_queries=[vector_query],
    select=["title", "locations", "key_phrases"],
    filter="locations/any(l: l eq 'New York')",
    top=3
)

# 3. Process Grounded Search Hits
print(f"[Search Results for Query: '{user_query}']\n")
for doc in results:
    print(f"Document Title: {doc.get('title')}")
    print(f"Locations Mentioned: {', '.join(doc.get('locations', []))}")
    print(f"Key Phrases: {', '.join(doc.get('key_phrases', [])[:4])}\n")
```

---

## 6. The Complete AI-103 Course Retrospective

With the completion of Episode 26, you have mastered the complete four-tier enterprise AI development lifecycle on Microsoft Azure:

```
+---------------------------------------------------------------------------------------+
|                                AI-103 CAPSTONE ARCHITECTURE                           |
+---------------------------------------------------------------------------------------+
|  TOPIC 1: APPS THAT RESPOND (Episodes 1 - 6)                                          |
|  - Azure Foundry Resource/Project Hierarchy, Catalog Evaluation, Leaderboards         |
|  - Entra ID Passwordless Auth, Responses API Server-Side State, Code Interpreter      |
|  - Managed Vector Stores (File Search RAG), Custom Function Calling, Responsible AI   |
+-------------------------------------------+-------------------------------------------+
                                            |
                                            v
+---------------------------------------------------------------------------------------+
|  TOPIC 2: AGENTS THAT ACT (Episodes 7 - 14)                                           |
|  - Autonomous Ambiguity Loops, Server-Side Foundry Agent Service Abstraction          |
|  - OpenAPI 3.0, Logic Apps, and Model Context Protocol (MCP) Tool Integration         |
|  - Centralized RAG with Foundry IQ, 1-Click Publishing to Teams and M365 Copilot      |
|  - Declarative Workflows (DAGs, Loops, JSON Schemas) & Microsoft Agent Framework     |
|  - Multi-Agent Orchestration (Sequential, Concurrent, Group Chat, Magentic SRE)       |
+-------------------------------------------+-------------------------------------------+
                                            |
                                            v
+---------------------------------------------------------------------------------------+
|  TOPIC 3: VOICE, SPEECH & TRANSLATION (Episodes 15 - 21)                              |
|  - Purpose-built Azure Language Tools (NER, Language Detect, PII Redaction) & MCP     |
|  - Multimodal Audio Models (`gpt-4o-mini-transcribe`, `gpt-4o-mini-tts`)              |
|  - Azure Speech SDK (`SpeechConfig`, `AudioConfig`, SSML Prosodic Markup)             |
|  - Speech MCP Server with Azure Blob Storage SAS authorization                        |
|  - Full-Duplex WebSockets (Voice Live Barge-In) & Multilingual Text/Speech Translation|
+-------------------------------------------+-------------------------------------------+
                                            |
                                            v
+---------------------------------------------------------------------------------------+
|  TOPIC 4: VISION, CONTENT UNDERSTANDING & SEARCH (Episodes 22 - 26)                   |
|  - Multimodal Vision Reasoning (Remote URLs and Local Base64 Ingestion)               |
|  - Image & Video Diffusion Synthesis (`FLUX.1-context-pro`, `Sora 2`, Video Remix)    |
|  - Azure Content Understanding Studio (Documents, Slides, Audio, Video Analyzers)     |
|  - Knowledge Mining with Azure AI Search (Cracking, Skillsets, Vectorization, RAG)    |
+---------------------------------------------------------------------------------------+
```

---

## 7. Summary & Verification Checklist

### 7.1 Key Takeaways

* **Enterprise Search Spine:** Azure AI Search indexes terabytes of corporate data and serves as the scalable retrieval engine for production agent grounding.
* **Pipeline Modularization:** Ingestion separates data source connections, document cracking, cognitive skill enrichment, and index scheduling.
* **Field Attribute Discipline:** Configure `searchable`, `filterable`, `sortable`, and `facetable` deliberately to optimize memory and query execution speed.
* **Multimodal RAG:** By verbalizing images and vectorizing textual captions, agents can semantically search diagrams, architectural blueprints, and photos.

### 7.2 Practical Verification Checklist

| Status | Verification Step | Expected Outcome |
| :---: | :--- | :--- |
| [ ] | Ingestion Pipeline Provisioning | Data Source, Cognitive Skillset, and Indexer successfully bound in Azure AI Search. |
| [ ] | Schema Attribute Validation | Primary key set; text content set as `searchable`; categories marked as `facetable`. |
| [ ] | Image Verbalization Test | Vision skill extracts descriptive text captions for embedded PDF figures. |
| [ ] | Knowledge Store Projections | Extracted images and normalized tables persisted to Azure Blob container. |
| [ ] | Hybrid Query Verification | Python client executes combined lexical and vector search with OData filters. |
| [ ] | Agent Grounding Validation | Foundry Agent successfully connects to AI Search knowledge base and cites documents. |
