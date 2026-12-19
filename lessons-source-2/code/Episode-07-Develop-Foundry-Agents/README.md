# Episode 07: Develop AI Agents with Microsoft Foundry and Visual Studio Code

## Overview
This module demonstrates programmatic interaction with the server-side **Microsoft Foundry Agent Service** using the `azure-ai-projects` Python SDK:
1. Connects to the Foundry Project Client using Entra ID (`DefaultAzureCredential`).
2. Retrieves a deployed server-side agent by name.
3. Initializes an agent conversation thread and executes an autonomous run.
4. Identifies and downloads generated binary file artifacts (e.g., Code Interpreter telemetry charts).

---

## Setup & Configuration

1. Navigate to this directory:
   ```bash
   cd /Users/sev1pi/Downloads/transcripts/AI-103/code/Episode-07-Develop-Foundry-Agents
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure `.env`:
   ```bash
   cp .env.example .env
   ```
   Set your high-level Project endpoint and deployed Agent name:
   ```ini
   AZURE_AI_PROJECT_ENDPOINT=https://<your-resource-name>.<region>.api.azureml.ms
   AZURE_AI_AGENT_NAME=IT Support Agent
   ```

---

## Running the Agent Client

Execute the agent client script:
```bash
python agent_runner.py
```

### Script Workflow
- Queries the IT Support Agent to analyze server telemetry.
- Intercepts generated charts and persists them locally into the `artifacts/` folder.
