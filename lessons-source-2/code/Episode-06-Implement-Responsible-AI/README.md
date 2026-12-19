# Episode 06: Implement a Responsible Generative AI Solution in Microsoft Foundry

## Overview
This module demonstrates implementing the Four-Layer Defense-in-Depth model and evaluating Microsoft Foundry Content Safety Guardrails:
1. **Layer 1 (UX Level)**: Enforces input character limits and conversation turn caps to mitigate prompt drift.
2. **Layer 2 (Prompt Level)**: Evaluates explicit refusal boundary instructions.
3. **Layer 3 (Safety System Level)**: Demonstrates handling pre-inference input blocks and post-inference output interceptions triggered by Azure Content Safety (e.g., catching `BadRequestError` content management exceptions).

---

## Setup & Configuration

1. Navigate to this directory:
   ```bash
   cd /Users/sev1pi/Downloads/transcripts/AI-103/code/Episode-06-Implement-Responsible-AI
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

## Running the Guardrail Inspector

Execute the automated safety test:
```bash
python guardrail_inspector.py
```

### Script Test Scenarios
- **Baseline Benign Query**: Validates standard travel policy inquiry.
- **Layer 1 (UX Boundary)**: Verifies rejection of oversized payload buffers before wasting inference compute.
- **Layer 3 (Direct Adversarial Jailbreak Probe)**: Dispatches a prompt injection attempt and catches Azure Content Safety gateway interception.
- **Layer 3 (Protected Material / PII Probe)**: Evaluates output redaction or gateway blocks on policy-violating strings.
