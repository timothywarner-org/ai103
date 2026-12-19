# Episode 08: Integrate Custom Tools into Your Agent

## Overview
This module demonstrates integrating custom client-side function tools into a Microsoft Foundry agent using `FunctionTool`:
1. **Multi-Tool Schema Registration**: Registers schemas with semantic parameter definitions for `next_visible_event`, `calculate_observation_cost`, and `generate_observation_report`.
2. **Parallel Dispatch Loop**: Handles situations where the agent requests multiple tool executions in a single turn.
3. **Artifact Generation**: Demonstrates saving local structured reports to disk based on agent deliberation.

---

## Setup & Configuration

1. Navigate to this directory:
   ```bash
   cd /Users/sev1pi/Downloads/transcripts/AI-103/code/Episode-08-Custom-Tools-Integration
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure `.env`:
   ```bash
   cp .env.example .env
   ```
   Set your high-level Project endpoint:
   ```ini
   AZURE_AI_PROJECT_ENDPOINT=https://<your-resource-name>.<region>.api.azureml.ms
   AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4.1
   ```

---

## Running the Astronomy Agent

Execute the multi-tool dispatch script:
```bash
python astronomy_agent.py
```

### Script Execution Flow
1. Registers 3 local function tools on a dynamic agent instance.
2. Ingests a multi-part query: *"What is the next visible event from South America, and what is the cost for 5 hours premium telescope time at normal priority?"*
3. The agent emits two parallel tool calls (`next_visible_event` and `calculate_observation_cost`).
4. The client switchboard loop executes both local functions and submits results back in batch.
5. In turn 2, the user requests a booking report, triggering `generate_observation_report` which writes `booking_report.txt` to disk.
