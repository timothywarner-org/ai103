# Episode 04: Develop Generative AI Apps That Use Tools

## Overview
This module demonstrates extending model reasoning with tools in Microsoft Foundry:
1. **Sandboxed Code Interpreter**: Offloads deterministic arithmetic and statistics to a managed Python execution environment.
2. **Custom Function Calling Switchboard Loop**: Registers structured tool schemas, intercepts model-generated `function_call` items, executes local functions, and returns outputs for final natural language synthesis.

---

## Setup & Configuration

1. Navigate to this directory:
   ```bash
   cd /Users/sev1pi/Downloads/transcripts/AI-103/code/Episode-04-Develop-Apps-With-Tools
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

## Running the Tools Demo

Execute the script:
```bash
python tools_demo.py
```

### Script Execution Sequence
1. **Demo 1 (Code Interpreter)**: Prompts the model to compute statistical metrics over raw data using sandboxed Python computation rather than fuzzy token guessing.
2. **Demo 2 (Custom Function Calling)**: Implements a local flight status and baggage policy lookup tool, demonstrating the full multi-turn switchboard interception and response synthesis loop.
