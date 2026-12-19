# Episode 01: Plan and Prepare to Develop AI Solutions on Azure

## Overview
This module validates your local development environment, authenticates to your Microsoft Azure subscription using Microsoft Entra ID passwordless credentials (`DefaultAzureCredential`), and verifies connectivity to both your Azure OpenAI endpoint and Microsoft Foundry Project workspace.

---

## Prerequisites
1. **Python 3.10+** installed.
2. **Azure CLI (`az`)** installed and authenticated via `az login`.
3. An active **Microsoft Foundry Project** and **Resource** provisioned at [ai.azure.com](https://ai.azure.com).
4. Role Assignment: Ensure your Entra ID user has the `Cognitive Services OpenAI User` and `Azure AI Developer` roles on the target resource.

---

## Setup & Installation

1. Navigate to this directory:
   ```bash
   cd /Users/sev1pi/Downloads/transcripts/AI-103/code/Episode-01-Plan-and-Prepare
   ```

2. Create and activate a virtual environment:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure your environment variables:
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and provide your specific Azure endpoints:
   ```ini
   AZURE_OPENAI_ENDPOINT=https://<your-foundry-resource-name>.openai.azure.com/openai/v1
   AZURE_AI_PROJECT_ENDPOINT=https://<your-foundry-resource-name>.<region>.api.azureml.ms
   AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4.1
   ```

---

## Running the Code

Execute the environment verification script:
```bash
python verify_environment.py
```

### Expected Output
```text
============================================================
  AI-103 Episode 1: Environment & Connectivity Verification
============================================================
[1/4] Resolving Microsoft Entra ID Credential...
      ✓ Credential resolved via: Azure CLI Session
[2/4] Acquiring Cognitive Services Bearer Token...
      ✓ Token acquired successfully.
[3/4] Testing Direct Model Endpoint Connectivity...
      ✓ Model 'gpt-4.1' responded: "Foundry connectivity verified."
[4/4] Validating Foundry Project Workspace...
      ✓ Successfully connected to Project Endpoint.
============================================================
  Status: ALL PRE-FLIGHT CHECKS PASSED
============================================================
```
