# Episode 19: Develop a Speech Agent with the Azure Speech MCP Server

## Overview
This module demonstrates building a voice-capable agent that leverages the **Azure Speech Model Context Protocol (MCP) Server**:
1. **Decoupled Audio Modality**: Connects a text-based reasoning agent to the Azure Speech MCP server.
2. **Azure Blob Storage SAS Authorization**: Demonstrates how binary audio waveforms are safely persisted and retrieved via Shared Access Signature (SAS) tokens with `Add`, `Create`, `Write`, and `List` permissions.
3. **Automated Tool Synthesis**: Dispatches synthesis prompts and retrieves cloud-hosted WAV/MP3 URLs.

---

## Setup & Configuration

1. Navigate to this directory:
   ```bash
   cd /Users/sev1pi/Downloads/transcripts/AI-103/code/Episode-19-Speech-Agent-MCP-Server
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure `.env`:
   ```bash
   cp .env.example .env
   ```
   Set your Project endpoint, deployed Speech Agent name, and Azure Blob Storage SAS URI:
   ```ini
   AZURE_AI_PROJECT_ENDPOINT=https://<your-resource-name>.<region>.api.azureml.ms
   AZURE_AI_AGENT_NAME=Speech Agent
   AZURE_STORAGE_BLOB_SAS_URL=https://<your-storage-account>.blob.core.windows.net/files?<sas-token>
   ```

---

## Running the Speech MCP Agent

Execute the client script:
```bash
python speech_mcp_client.py
```

### Script Execution Sequence
- Queries agent: *"Synthesize a formal departure announcement for Flight CP-104 using Sonia's neural voice and provide the audio file download link."*
- Agent calls Azure Speech MCP Server, streams binary output directly to your Azure Blob container, and returns the signed SAS download link.
