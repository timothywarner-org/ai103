# Episode 16: Develop a Text Analysis Agent with the Azure Language MCP Server

## Overview
This module demonstrates connecting autonomous agents to the native **Azure Language Model Context Protocol (MCP) Server**:
1. Interacts with a server-side agent equipped with the Azure Language MCP tool.
2. Demonstrates prompt disambiguation where the agent automatically offloads deterministic entity recognition and PII scrubbing to specialized cognitive tools.
3. Incurs zero custom switchboard code while leveraging purpose-built NLP accuracy.

---

## Setup & Configuration

1. Navigate to this directory:
   ```bash
   cd /Users/sev1pi/Downloads/transcripts/AI-103/code/Episode-16-Text-Analysis-Language-MCP
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure `.env`:
   ```bash
   cp .env.example .env
   ```
   Set your target Project endpoint and deployed Language Agent name:
   ```ini
   AZURE_AI_PROJECT_ENDPOINT=https://<your-resource-name>.<region>.api.azureml.ms
   AZURE_AI_AGENT_NAME=Text Analysis Agent
   AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4.1
   ```

---

## Running the Language MCP Agent

Execute the script:
```bash
python language_mcp_agent.py
```

### Script Verification
- Submits unformatted incident text containing names, dates, and email addresses.
- The agent calls the Azure Language MCP Server (`recognize_entities` / `recognize_pii_entities`) and outputs both structured entity lists and sanitized text.
