# AI-103 Episode 25: Analyze Documents with Content Understanding

> **Measurable Learning Objective:** By the end of this guide, you will be able to construct unified Content Understanding analyzers across four distinct modalities (Documents, Slides, Audio, and Video), design nested and derived field schemas, compile analyzers declaratively via `client.begin_create_analyzer()`, process binary payloads via `client.begin_analyze_binary()`, and establish enterprise confidence score thresholds ($\ge 0.9$) for automated straight-through processing vs. human-in-the-loop escalation.

---

## 1. Unified Multi-Modal Extraction Across Enterprise Formats

Enterprise information rarely arrives in clean relational tables. Azure Content Understanding provides a single, unified extraction engine spanning heterogeneous operational media:

```
+---------------------------------------------------------------------------------+
|                       CONTENT UNDERSTANDING MULTI-MODAL SCOPE                   |
+---------------------------------------------------------------------------------+
|  MODALITY           | SOURCE INPUT SAMPLES          | EXTRACTED TYPED ARTIFACTS |
+---------------------+-------------------------------+---------------------------+
|  1. Invoices & Forms| PDF invoices, purchase orders,| Bounding box field maps,  |
|                     | W-2 tax forms, sales receipts | nested line items, totals |
+---------------------+-------------------------------+---------------------------+
|  2. Presentation    | Slide decks, infographics,    | Extracted slide summaries,|
|     Slides          | quarterly earnings graphics   | nested chart data arrays  |
+---------------------+-------------------------------+---------------------------+
|  3. Voice Audio     | Voicemail MP3s, customer      | Audio transcription,      |
|                     | call center recordings        | action items, caller PII  |
+---------------------+-------------------------------+---------------------------+
|  4. Meeting Video   | Recorded Teams MP4 calls,     | Transcribed speech +      |
|                     | security video footage        | visual slide action items |
+---------------------------------------------------------------------------------+
```

```
                       UNIFIED CONTENT UNDERSTANDING PIPELINE
                                         |
[ RAW ASSETS: Invoices (PDF) | Slides (PNG) | Voicemail (MP3) | Meetings (MP4) ]
                                         |
                                         v
+-------------------------------------------------------------------------------+
|  AZURE CONTENT UNDERSTANDING STUDIO & RUNTIME                                 |
|  - Base Analyzers: `prebuilt-document`, `prebuilt-receipt`, `prebuilt-audio`  |
|  - Reasoning & Vector Foundation: `gpt-4.1` + `text-embedding-3-large`       |
|  - Custom Schema Definition: Typed fields, nested lists, derived aggregations |
+-------------------------------------------------------------------------------+
                                         |
                                         v
+-------------------------------------------------------------------------------+
|  STRUCTURED EXTRACTION ARTIFACTS WITH CONFIDENCE SCORES                       |
|  - Fields extracted: Text values, bounding polygons, normalized dates/numbers |
|  - Confidence Evaluation:                                                     |
|    * Confidence >= 0.90 (90%+) --> Straight-Through Automated Processing      |
|    * Confidence < 0.90 (<90%)  --> Flagged for Human-in-the-Loop Verification |
+-------------------------------------------------------------------------------+
```

---

## 2. Modality Deep Dive: Extraction Schemas & Derived Calculations

### 2.1 Documents & Invoices
* **Structural Line Items:** Extracted as a nested `List of Objects` where each entry contains typed sub-properties (`description: string`, `price: number`, `quantity: integer`, `item_total: number`).
* **Derived / Calculated Fields:** Schemas can instruct the underlying reasoning engine to compute mathematical aggregations not explicitly printed on the source page (e.g., computing `total_quantity` by summing item counts).

### 2.2 Audio (Voicemails & Call Center Ingestion)
* Ingests acoustic audio frames without separate transcription preprocessing.
* Extracts structured metadata: `caller_name: string`, `call_summary: string`, `requested_action: string`, `callback_phone: string`, `alternative_contacts: list[string]`.

### 2.3 Video (Teams Meetings & Virtual Calls)
* Jointly synchronizes linguistic audio transcripts with temporal visual frame changes.
* Extracts multi-dimensional action items: `task_description: string` mapped directly to `assigned_participant: string` and visual slide summaries.

---

## 3. Code-First Analyzer Creation & Binary Ingestion

Developers can author, compile, and execute analyzers entirely within code, bypassing manual portal clicks:

```
+-------------------------------------------------------------------------------+
|                       CODE-FIRST ANALYZER LIFECYCLE                           |
+-------------------------------------------------------------------------------+
|  1. Define Schema JSON   | Base analyzer, model mapping, and typed fields     |
+--------------------------+----------------------------------------------------+
|  2. Compile Analyzer     | client.begin_create_analyzer(id, schema, replace)   |
+--------------------------+----------------------------------------------------+
|  3. Dispatch Binary File | client.begin_analyze_binary(id, file_bytes)         |
+--------------------------+----------------------------------------------------+
|  4. Ingest Typed Output  | Inspect result.contents[0].fields & confidence     |
+-------------------------------------------------------------------------------+
```

---

## 4. Implementation Walkthrough: Business Card Analyzer

### 4.1 Step 1: Compile the Custom Analyzer

```python
import os
from azure.identity import DefaultAzureCredential
from azure.ai.contentunderstanding import ContentUnderstandingClient

endpoint = os.environ["AZURE_CONTENT_UNDERSTANDING_ENDPOINT"]
client = ContentUnderstandingClient(endpoint=endpoint, credential=DefaultAzureCredential())

analyzer_id = "business-card-analyzer"

# Declarative Schema Definition
analyzer_schema = {
    "baseAnalyzerId": "prebuilt-document",
    "models": {
        "chat": "gpt-4.1",
        "embedding": "text-embedding-3-large"
    },
    "fieldSchema": {
        "fields": {
            "company": {"type": "string", "description": "The employer or business organization name."},
            "contact_name": {"type": "string", "description": "Full personal name of the individual."},
            "title": {"type": "string", "description": "Professional job role or business title."},
            "email": {"type": "string", "description": "Business email address."},
            "phone": {"type": "string", "description": "Primary office or mobile telephone number."}
        }
    }
}

print(f"[Compiling Custom Analyzer '{analyzer_id}'...]")
create_poller = client.begin_create_analyzer(
    analyzer_id=analyzer_id,
    definition=analyzer_schema,
    allow_replace=True
)

created_analyzer = create_poller.result()
print(f"[Analyzer Compiled Successfully]: {created_analyzer.analyzer_id}")
```

### 4.2 Step 2: Execute Analysis & Enforce Confidence Gate

```python
# 1. Ingest Scanned Business Card Binary
card_file_path = "cards/executive_card.jpg"
with open(card_file_path, "rb") as f:
    binary_card_data = f.read()

# 2. Dispatch Binary Analysis
print(f"[Analyzing {card_file_path} against '{analyzer_id}'...]")
analyze_poller = client.begin_analyze_binary(
    analyzer_id=analyzer_id,
    binary_data=binary_card_data
)

analysis_result = analyze_poller.result()
extracted_fields = analysis_result.contents[0].fields

# 3. Enterprise Confidence Gating (Threshold >= 0.90)
CONFIDENCE_THRESHOLD = 0.90

print("\n--- Field Extraction Results ---")
for field_key, field_data in extracted_fields.items():
    val = field_data.value
    conf = field_data.confidence or 1.0 # Default 1.0 for certain models

    status = "AUTOMATED" if conf >= CONFIDENCE_THRESHOLD else "FLAGGED_FOR_HUMAN_REVIEW"
    print(f"[{field_key.upper()}]: {val} | Conf: {conf:.2f} | Gate: {status}")
```

---

## 5. Summary & Verification Checklist

### 5.1 Key Takeaways

* **Universal Processing Platform:** Content Understanding unifies documents, slides, audio recordings, and video footage beneath one consistent API and schema framework.
* **Declarative Schemas:** Pre-define exact field names, semantic descriptions, and strict return types (`string`, `number`, `list[object]`).
* **Intelligent Derivations:** Use schema descriptions to prompt the underlying model to perform derived calculations (e.g., summing item counts or calculating invoice totals).
* **Confidence Scoring Governance:** Enterprise straight-through automation requires confidence scores $\ge 0.90$; values below threshold must be quarantined for human validation.

### 5.2 Practical Verification Checklist

| Status | Verification Step | Expected Outcome |
| :---: | :--- | :--- |
| [ ] | Schema Definition Authoring | JSON schema declares base analyzer (`prebuilt-document`) and typed field contracts. |
| [ ] | Programmatic Analyzer Creation | `client.begin_create_analyzer()` compiles and registers analyzer ID. |
| [ ] | Binary Payload Ingestion | `client.begin_analyze_binary()` streams raw JPEG/PDF bytes without base64 wrapper. |
| [ ] | Nested Object Extraction | Invoices correctly parse line items as structured object arrays. |
| [ ] | Audio/Video Transcription | Studio extracts accurate speaker summaries and action item matrices from media. |
| [ ] | Confidence Evaluation Gate | Automated workflow validates field confidence against 0.90 straight-through criteria. |
