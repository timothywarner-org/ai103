# Episode 22: Develop a Vision-Enabled Generative AI Application

## Overview
This module demonstrates visual reasoning using multimodal models (`gpt-4.1`):
1. **Multi-Part Message Construction**: Packages textual prompts and visual tokens in a unified message array.
2. **Remote Image Ingestion**: Queries images hosted on cloud URLs or Azure Blob SAS endpoints.
3. **In-Memory Base64 Ingestion**: Encodes local image binaries into RFC 2397 Data URLs (`data:image/jpeg;base64,...`) for local inspection.

---

## Setup & Configuration

1. Navigate to this directory:
   ```bash
   cd /Users/sev1pi/Downloads/transcripts/AI-103/code/Episode-22-Vision-Enabled-GenAI-App
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure `.env`:
   ```bash
   cp .env.example .env
   ```
   Set your target Azure OpenAI endpoint and model deployment:
   ```ini
   AZURE_OPENAI_ENDPOINT=https://<your-resource-name>.openai.azure.com/openai/v1
   AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4.1
   ```

---

## Running the Visual Chat App

Execute the script:
```bash
python visual_chat_app.py
```

### Script Demonstrations
- **Mode 1 (Remote URL)**: Submits public URL of an apple/orange and requests culinary recipe pairings.
- **Mode 2 (Local Base64)**: Reads local `sample_produce.png`, converts to base64 data URI, and prompts the model to classify ripeness and culinary uses.
