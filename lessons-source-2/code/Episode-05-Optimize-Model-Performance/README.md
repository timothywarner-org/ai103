# Episode 05: Optimize Generative AI Model Performance with Microsoft Foundry

## Overview
This module demonstrates optimization techniques across the Foundry Decision Matrix:
1. **Advanced Prompt Engineering**: Implements strict negative boundaries, explicit output templates, Few-Shot In-Context Learning, and Chain-of-Thought (CoT) decomposition.
2. **Supervised Fine-Tuning (SFT) Dataset Validator**: Validates multi-turn JSONL conversational training files against Microsoft Foundry schema requirements before submitting fine-tuning jobs.

---

## Setup & Configuration

1. Navigate to this directory:
   ```bash
   cd /Users/sev1pi/Downloads/transcripts/AI-103/code/Episode-05-Optimize-Model-Performance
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

## Running the Code

### 1. Test Advanced Prompt Patterns
Executes negative boundaries, templated schemas, few-shot classifiers, and chain-of-thought:
```bash
python prompt_optimization_demo.py
```

### 2. Validate SFT Fine-Tuning Data
Runs structural pre-flight validation on `sample_training_data.jsonl` to ensure compliance with Foundry SFT formats:
```bash
python validate_fine_tuning_jsonl.py sample_training_data.jsonl
```
