# Episode 10: Build Knowledge-Enhanced AI Agents with Foundry IQ

## Overview
This module demonstrates building enterprise knowledge-grounded agents using **Foundry IQ**:
1. Connects to an agent attached to a Foundry IQ Knowledge Base (backed by Azure AI Search vector indexes).
2. Submits domain-specific queries requiring private catalog data.
3. Enforces strict anti-hallucination instructions and parses explicit source document citations.

---

## Setup & Configuration

1. Navigate to this directory:
   ```bash
   cd /Users/sev1pi/Downloads/transcripts/AI-103/code/Episode-10-Foundry-IQ-Knowledge-Agents
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure `.env`:
   ```bash
   cp .env.example .env
   ```
   Set your high-level Project endpoint and deployed Product Expert Agent name:
   ```ini
   AZURE_AI_PROJECT_ENDPOINT=https://<your-resource-name>.<region>.api.azureml.ms
   AZURE_AI_AGENT_NAME=Product Expert Agent
   ```

---

## Running the Knowledge Agent

Execute the script:
```bash
python knowledge_agent.py
```

### Verification
- Submits queries regarding Contoso outdoor gear and tent weatherproofing.
- Validates that the agent grounds its answer strictly in the attached knowledge base and generates valid citations.
