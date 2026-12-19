# AI-103 Episode 15: Analyze Text with Azure Language in Foundry Tools

> **Measurable Learning Objective:** By the end of this guide, you will be able to evaluate the architectural trade-offs between purpose-built NLP models and general-purpose LLMs, connect to Azure AI Language services via `TextAnalyticsClient`, and implement deterministic language detection, Named Entity Recognition (NER), and Personally Identifiable Information (PII) extraction and redaction.

---

## 1. Architectural Comparison: Purpose-Built NLP vs. General LLMs

While Large Language Models can perform text classification, Azure's pre-built AI Language tools (formerly Azure Cognitive Services) remain technically and economically superior for deterministic natural language processing:

```
+---------------------------------------------------------------------------------+
|                       PURPOSE-BUILT NLP VS. GENERAL LLMS                        |
+---------------------------------------------------------------------------------+
|  EVALUATION AXIS    | AZURE AI LANGUAGE TOOLS       | GENERAL-PURPOSE LLMS      |
+---------------------+-------------------------------+---------------------------+
|  Economic Cost      | Billed per document / record  | Billed per input/output   |
|                     | (Orders of magnitude cheaper) | token (High token drain)  |
+---------------------+-------------------------------+---------------------------+
|  Determinism        | 100% deterministic & identical| Probabilistic variance &  |
|                     | across repeated executions    | non-deterministic outputs |
+---------------------+-------------------------------+---------------------------+
|  Inference Latency  | Low, sub-second response time | Autoregressive latency    |
|                     | without cold start            | (Time-to-first-token lag) |
+---------------------+-------------------------------+---------------------------+
|  Language Coverage  | Dedicated recognition models  | Skewed toward high-resource|
|                     | for 100+ global dialects      | languages in web corpus   |
+---------------------+-------------------------------+---------------------------+
|  Model Deployment   | Zero provisioning overhead;   | Requires explicit GPU     |
|                     | ready on project creation     | endpoint deployment & PTU |
+---------------------------------------------------------------------------------+
```

---

## 2. Core Natural Language Processing Capabilities

Azure AI Language exposes three essential single-purpose micro-models accessible via a unified client:

```
+---------------------------------------------------------------------------------+
|                       AZURE AI LANGUAGE CORE CAPABILITIES                       |
+---------------------------------------------------------------------------------+
|  CAPABILITY          | FUNCTIONAL MECHANISM           | PRIMARY USE CASE        |
+----------------------+--------------------------------+-------------------------+
|  1. Language         | Detects primary spoken/written | Inbound message routing |
|     Detection        | language and ISO-639 code      | to specialized agents   |
+----------------------+--------------------------------+-------------------------+
|  2. Named Entity     | Identifies real-world entities | Search engine indexing, |
|     Recognition (NER)| (Person, Organization, Place)  | knowledge graph creation|
+----------------------+--------------------------------+-------------------------+
|  3. PII Extraction   | Locates sensitive identifiers  | Regulatory compliance   |
|     & Redaction      | (SSN, Email, CC) and redacts   | (GDPR, HIPAA, PCI-DSS)  |
+---------------------------------------------------------------------------------+
```

```
                          AZURE LANGUAGE EXTRACTION PIPELINE
                                          |
         +--------------------------------+--------------------------------+
         |                                |                                |
         v                                v                                v
[ LANGUAGE DETECTION ]          [ NAMED ENTITIES (NER) ]        [ PII REDACTION ]
  * Input: Raw Customer Text      * Extracts:                     * Redacts:
  * Returns:                      - Person: "John Smith"          - SSN: [REDACTED]
    - Language: "English"         - Org: "Contoso Bank"           - Phone: [REDACTED]
    - ISO Code: "en"              - Location: "Seattle"           - Email: [REDACTED]
    - Confidence: 1.0             - DateTime / Quantity           * Returns clean text
```

---

## 3. Endpoint Topologies: AI Services vs. Model Endpoints

Notice the specific URI structure required when connecting to specialized Foundry cognitive tools:

```
+-------------------------------------------------------------------------------+
|                         FOUNDRY ENDPOINT TOPOLOGY                             |
+-------------------------------------------------------------------------------+
|  RESOURCE TYPE          | URI STRUCTURE                                       |
+-------------------------+-----------------------------------------------------+
|  Azure Language / Tools | https://<foundry-resource>.services.ai.azure.com/   |
|  OpenAI Chat Models     | https://<foundry-resource>.openai.azure.com/openai/v1|
|  Foundry Project Hub    | https://<foundry-resource>.<region>.api.azureml.ms  |
+-------------------------------------------------------------------------------+
```

---

## 4. Implementation Walkthrough: Text Analytics Pipeline

```python
import os
from azure.identity import DefaultAzureCredential
from azure.ai.textanalytics import TextAnalyticsClient

# 1. Initialize Text Analytics Client using Entra ID
endpoint = os.environ["AZURE_LANGUAGE_ENDPOINT"] # e.g. https://<res>.services.ai.azure.com/
credential = DefaultAzureCredential()

client = TextAnalyticsClient(endpoint=endpoint, credential=credential)

# 2. Raw Ingest Document
customer_review = (
    "I stayed at Contoso Grand Hotel in Seattle last Friday. "
    "The front desk manager, Alice Smith, resolved my billing dispute immediately. "
    "You can reach me at john.doe@email.com or 555-0199."
)

print(f"[Input Document]:\n{customer_review}\n")

# 3. Detect Language
lang_response = client.detect_language(documents=[customer_review])[0]
print(f"Detected Language: {lang_response.primary_language.name} (Code: {lang_response.primary_language.iso6391_name})")

# 4. Extract Named Entities (NER)
entities_response = client.recognize_entities(documents=[customer_review])[0]
print("\nExtracted Named Entities:")
for entity in entities_response.entities:
    print(f" - [{entity.category}] {entity.text} (Confidence: {entity.confidence_score:.2f})")

# 5. Recognize and Redact Personally Identifiable Information (PII)
pii_response = client.recognize_pii_entities(documents=[customer_review])[0]
print("\nDetected PII Entities:")
for pii_entity in pii_response.entities:
    print(f" - [{pii_entity.category}] {pii_entity.text}")

print(f"\nSanitized Redacted Output:\n{pii_response.redacted_text}")
```

---

## 5. Summary & Verification Checklist

### 5.1 Key Takeaways

* **Cost & Determinism Optimization:** Purpose-built NLP models eliminate token drain and deliver 100% deterministic entity extraction, language classification, and PII redaction.
* **Unified Client Architecture:** The `azure-ai-textanalytics` SDK interacts with all three capabilities through a single authenticated `TextAnalyticsClient`.
* **PII Redaction Pipeline:** Always execute PII redaction as an ingress step prior to storing transcripts, publishing testimonials, or training downstream vector search indexes.
* **Zero Model Provisioning:** Language tools are pre-provisioned inside the Foundry Resource container and available immediately without allocating dedicated compute.

### 5.2 Practical Verification Checklist

| Status | Verification Step | Expected Outcome |
| :---: | :--- | :--- |
| [ ] | Configure Language Endpoint | Set environment variable to `*.services.ai.azure.com` domain. |
| [ ] | Authenticate Client | `TextAnalyticsClient` instantiates cleanly via `DefaultAzureCredential`. |
| [ ] | Validate Language Detection | Correctly flags mixed input language and returns ISO-639 code. |
| [ ] | Validate NER Extraction | Correctly tags Organizations, Persons, and Locations with high confidence. |
| [ ] | Validate PII Sanitization | Sensitive email and phone digits successfully scrubbed with `*` or `[REDACTED]`. |
| [ ] | Batch Processing Execution | Pipeline processes arrays of documents without individual per-call connection overhead. |
