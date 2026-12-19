# Episode 25: Analyze Documents with Content Understanding

## Overview
This module demonstrates code-first document extraction using **Azure Content Understanding**:
1. **Declarative Schema Definition**: Defines nested fields (`LineItems: list[object]`) and derived calculations (`TotalQuantity`).
2. **Code-First Compilation**: Compiles and registers custom analyzers via `client.begin_create_analyzer()`.
3. **Binary Document Ingestion**: Ingests raw document binaries via `client.begin_analyze_binary()`.
4. **Enterprise Confidence Gating**: Implements automated straight-through processing for fields with confidence $\ge 0.90$, escalating lower scores to a human-in-the-loop queue.

---

## Setup & Configuration

1. Navigate to this directory:
   ```bash
   cd /Users/sev1pi/Downloads/transcripts/AI-103/code/Episode-25-Content-Understanding-Documents
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure `.env`:
   ```bash
   cp .env.example .env
   ```
   Set your Content Understanding endpoint:
   ```ini
   AZURE_CONTENT_UNDERSTANDING_ENDPOINT=https://<your-resource-name>.services.ai.azure.com/
   AZURE_DOCUMENT_ANALYZER_ID=invoice-analyzer-v1
   ```

---

## Running Document Content Understanding

Execute the compilation and analysis pipeline:
```bash
python compile_and_analyze_document.py
```

### Script Execution Sequence
1. Compiles custom `invoice-analyzer-v1` with typed fields (`invoice_id`, `customer_name`, `line_items`, `total_due`).
2. Ingests raw binary document data.
3. Evaluates confidence scores across extracted fields and applies the $\ge 0.90$ enterprise verification gate.
