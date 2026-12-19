# Episode 11: Integrate Your Agent with Microsoft 365

## Overview
This module demonstrates preparing and validating agents for deployment to **Microsoft Teams** and **Microsoft 365 Copilot Chat**:
1. **Teams App Manifest Schema (`teams_manifest.json`)**: Configures the declarative app manifest connecting Microsoft 365 with the underlying Azure Bot Service and Entra ID Agent Identity.
2. **Pre-Publishing Manifest Validator (`m365_agent_manifest_validator.py`)**: Runs structural checks on icons, privacy URLs, bot IDs, and developer scopes before submitting to M365 Tenant Admin.

---

## Setup & Configuration

1. Navigate to this directory:
   ```bash
   cd /Users/sev1pi/Downloads/transcripts/AI-103/code/Episode-11-Microsoft-365-Agent-Integration
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure `.env`:
   ```bash
   cp .env.example .env
   ```
   Set your Bot Service App ID and tenant details:
   ```ini
   M365_BOT_APP_ID=00000000-0000-0000-0000-000000000000
   M365_TENANT_ID=00000000-0000-0000-0000-000000000000
   ```

---

## Running the Manifest Validator

Run pre-publishing validation:
```bash
python m365_agent_manifest_validator.py teams_manifest.json
```

### Checks Performed
- Validates manifest schema against Microsoft 365 Teams App v1.16+ standards.
- Checks presence of Entra ID Agent Identity GUIDs.
- Verifies HTTPS protocol compliance for privacy, terms of use, and valid scope declarations.
