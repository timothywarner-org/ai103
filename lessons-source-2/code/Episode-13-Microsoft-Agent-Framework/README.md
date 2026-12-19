# Episode 13: Develop an AI Agent with the Microsoft Agent Framework

## Overview
This module demonstrates building autonomous agents using the **Microsoft Agent Framework** (the unified GA successor to Semantic Kernel and AutoGen):
1. **Provider Abstraction**: Interacts with Azure OpenAI models using client abstractions decoupled from provider-specific APIs.
2. **Zero-Boilerplate Tool Binding (`@tool`)**: Eliminates manual client switchboards and `requires_action` loops by directly decorating native Python functions.
3. **Automated Expense Claim Workflow**: Parses unformatted receipt data, computes totals, and automatically executes tool actions.

---

## Setup & Configuration

1. Navigate to this directory:
   ```bash
   cd /Users/sev1pi/Downloads/transcripts/AI-103/code/Episode-13-Microsoft-Agent-Framework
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

## Running the Expense Agent

Execute the agent:
```bash
python expense_agent.py
```

### Key Framework Capabilities Highlighted
- **Native Typing**: Tool parameters (`recipient: str, subject: str, body: str`) automatically infer JSON schema definitions.
- **Transparent Dispatch**: The agent deliberates over the input receipts, calculates sums, invokes `submit_claim()` without manual event loop wiring, and prints an itemized confirmation code.
