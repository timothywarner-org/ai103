# Episode 12: Build Agent-Driven Workflows Using Microsoft Foundry

## Overview
This module demonstrates authoring and invoking **Agent-Driven Workflows** in Microsoft Foundry:
1. **Server-Side Workflow Invocation (`invoke_workflow.py`)**: Demonstrates calling a published Foundry workflow by name via `extra_body.agent_reference`.
2. **Deterministic DAG Execution Simulator**: A self-contained local implementation of the Contoso Pay support triage DAG (Triage Agent -> JSON Schema validation -> Conditional branching on confidence/category -> Resolution Agent).

---

## Setup & Configuration

1. Navigate to this directory:
   ```bash
   cd /Users/sev1pi/Downloads/transcripts/AI-103/code/Episode-12-Agent-Driven-Workflows
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure `.env`:
   ```bash
   cp .env.example .env
   ```
   Set your Project and model endpoints:
   ```ini
   AZURE_OPENAI_ENDPOINT=https://<your-resource-name>.openai.azure.com/openai/v1
   AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4.1
   AZURE_AI_PROJECT_ENDPOINT=https://<your-resource-name>.<region>.api.azureml.ms
   ```

---

## Running the Workflow Demo

Run the triage workflow:
```bash
python invoke_workflow.py
```

### Workflow Graph Executed
- **Input**: Array of unclassified support tickets (e.g., duplicate billing charge, 403 API error, CSV export inquiry).
- **Node 1 (Triage Agent)**: Extracts typed JSON (`customer_issue`, `category`, `confidence`).
- **Conditional Branching**:
  - `confidence < 0.6` -> Emits clarification request.
  - `category == "Billing"` -> Escalates ticket to human financial support team.
  - `category in ["Technical", "General"]` -> Routes ticket to automated Resolution Agent.
