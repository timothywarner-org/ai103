# Episode 15: Analyze Text with Azure Language in Foundry Tools

## Overview
This module demonstrates leveraging purpose-built **Azure AI Language** micro-services via `TextAnalyticsClient`:
1. **Language Detection**: Identifies primary language and ISO-639 code.
2. **Named Entity Recognition (NER)**: Extracts real-world entities (Persons, Organizations, Locations, DateTime, Quantities).
3. **PII Detection & Redaction**: Sanitizes customer reviews, incident logs, and support tickets by masking sensitive credit cards, SSNs, phone numbers, and email addresses.

---

## Setup & Configuration

1. Navigate to this directory:
   ```bash
   cd /Users/sev1pi/Downloads/transcripts/AI-103/code/Episode-15-Text-Analytics-Language-Tools
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure `.env`:
   ```bash
   cp .env.example .env
   ```
   Set your Language AI Services endpoint (under `services.ai.azure.com`):
   ```ini
   AZURE_LANGUAGE_ENDPOINT=https://<your-resource-name>.services.ai.azure.com/
   ```

---

## Running the Text Analytics Pipeline

Execute the script:
```bash
python text_analytics_pipeline.py
```

### Expected Output
- Detects source language (e.g. English, `en`).
- Prints extracted typed entities with confidence scores.
- Returns a sanitized, fully redacted string replacing sensitive personal data with `*` or `[REDACTED]`.
