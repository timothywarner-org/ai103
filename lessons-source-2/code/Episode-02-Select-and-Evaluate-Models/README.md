# Episode 02: Select, Deploy, and Evaluate Microsoft Foundry Models

## Overview
This module implements automated model benchmarking and LLM-as-a-Judge evaluation. It demonstrates:
1. **Side-by-Side Model Comparison**: Measures latency, output length, and reasoning structure across two deployed models (e.g., `gpt-4.1` vs. `gpt-4.1-mini`).
2. **Automated LLM-as-a-Judge**: Uses an evaluator model to score candidate outputs on **Relevance**, **Fluency**, and **Refusal Quality**.

---

## Setup & Configuration

1. Navigate to this directory:
   ```bash
   cd /Users/sev1pi/Downloads/transcripts/AI-103/code/Episode-02-Select-and-Evaluate-Models
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure `.env`:
   ```bash
   cp .env.example .env
   ```
   Set your primary candidate models:
   ```ini
   AZURE_OPENAI_ENDPOINT=https://<your-resource-name>.openai.azure.com/openai/v1
   CANDIDATE_MODEL_PRIMARY=gpt-4.1
   CANDIDATE_MODEL_SECONDARY=gpt-4.1-mini
   EVALUATOR_JUDGE_MODEL=gpt-4.1
   ```

---

## Running the Evaluation

Execute the evaluation script:
```bash
python evaluate_models.py
```

### Script Workflow
- Ingests test prompts from `test_dataset.json` (including logic puzzles and policy edge cases).
- Executes synchronous inference calls against both candidate models and records elapsed time.
- Submits candidate answers to the LLM judge for scoring (1-5 scale) with structured rationales.
- Outputs a Markdown summary table of results.
