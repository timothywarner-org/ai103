# Episode 14: Orchestrate a Multi-Agent Solution Using the Microsoft Agent Framework

## Overview
This module demonstrates multi-agent orchestration by implementing a **Sequential Multi-Agent Pipeline**:
1. **Agent 1 (Summarizer)**: Condenses raw, noisy customer feedback into exactly one objective sentence.
2. **Agent 2 (Classifier)**: Categorizes the summary into `Positive`, `Negative`, `Bug`, or `Feature_Request`.
3. **Agent 3 (Backlog Action Agent)**: Formulates an actionable product engineering task based on the prior agents' outputs.

---

## Setup & Configuration

1. Navigate to this directory:
   ```bash
   cd /Users/sev1pi/Downloads/transcripts/AI-103/code/Episode-14-Multi-Agent-Orchestration
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure `.env`:
   ```bash
   cp .env.example .env
   ```
   Set your target endpoint:
   ```ini
   AZURE_OPENAI_ENDPOINT=https://<your-resource-name>.openai.azure.com/openai/v1
   AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4.1
   ```

---

## Running the Multi-Agent Pipeline

Execute the pipeline:
```bash
python multi_agent_pipeline.py
```

### Pipeline Progression Observed
- **Ingest**: Lengthy multi-sentence customer complaint regarding UI glare during late-night shifts.
- **Stage 1**: Summarizer distills core pain point.
- **Stage 2**: Classifier outputs `Feature_Request`.
- **Stage 3**: Action agent generates ticket: *"Log backlog ticket for UX enhancement: Add automatic dark mode toggle"*.
