# Episode 03: Develop a Generative AI Chat App with Microsoft Foundry

## Overview
This module demonstrates building conversational chat applications against Azure OpenAI endpoints in Microsoft Foundry. It covers:
1. **Responses API vs. ChatCompletions API**: Contrats server-side conversation state management (`previous_response_id`) with manual client-side message array appending.
2. **Entra ID Passwordless Authentication**: Acquires dynamic bearer tokens via `DefaultAzureCredential`.
3. **Asynchronous Non-Blocking Chat Loop**: Uses `AsyncOpenAI` for concurrent, responsive terminal I/O.

---

## Setup & Configuration

1. Navigate to this directory:
   ```bash
   cd /Users/sev1pi/Downloads/transcripts/AI-103/code/Episode-03-Develop-Chat-App
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure `.env`:
   ```bash
   cp .env.example .env
   ```
   Set your endpoint and deployment name:
   ```ini
   AZURE_OPENAI_ENDPOINT=https://<your-resource-name>.openai.azure.com/openai/v1
   AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4.1
   ```

---

## Running the Chat Application

Run the asynchronous chat app:
```bash
python chat_app.py
```

### Modes Supported
- **Responses API Mode (Default)**: Tracks conversation history using `previous_response_id`, maintaining an $O(1)$ constant network payload size.
- **Comparison Inspection**: Type `/inspect` during chat to view current state tracking mechanisms and token payload metrics.
- Type `exit` or `quit` to conclude the session.
