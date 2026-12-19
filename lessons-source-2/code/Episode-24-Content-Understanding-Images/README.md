# Episode 24: Analyze Images with Content Understanding

## Overview
This module demonstrates structured image metadata extraction using **Azure Content Understanding**:
1. **Schema-Driven Extraction**: Bypasses unstructured visual conversational chat to extract strictly typed JSON fields (`description: string`, `tags: list[string]`).
2. **Analyzer Poller Pattern**: Submits raw image bytes to a compiled Content Understanding Analyzer using `client.begin_analyze()`.
3. **High-Throughput Ingestion**: Designed for batch cataloging of inventory items, screenshots, and visual inspection frames.

---

## Setup & Configuration

1. Navigate to this directory:
   ```bash
   cd /Users/sev1pi/Downloads/transcripts/AI-103/code/Episode-24-Content-Understanding-Images
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure `.env`:
   ```bash
   cp .env.example .env
   ```
   Set your Content Understanding endpoint and compiled Analyzer ID:
   ```ini
   AZURE_CONTENT_UNDERSTANDING_ENDPOINT=https://<your-resource-name>.services.ai.azure.com/
   AZURE_CONTENT_ANALYZER_ID=wildlife-analyzer
   ```

---

## Running Image Content Understanding

Execute the analysis script:
```bash
python image_content_understanding.py
```

### Script Output
- Ingests `sample_inventory.png`.
- Resolves the asynchronous poller and prints the typed `description` and extracted `tags` list.
