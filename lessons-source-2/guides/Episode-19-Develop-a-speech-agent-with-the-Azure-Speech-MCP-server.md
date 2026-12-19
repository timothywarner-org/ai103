# AI-103 Episode 19: Develop a Speech Agent with the Azure Speech MCP Server

> **Measurable Learning Objective:** By the end of this guide, you will be able to provision and connect the native Azure Speech Model Context Protocol (MCP) server to Microsoft Foundry agents, configure Azure Blob Storage containers with Shared Access Signature (SAS) tokens for binary audio persistence, and execute agent-driven speech-to-text and text-to-speech workflows without client-side audio plumbing.

---

## 1. Architectural Motivation: Decoupling Voice from Model Modality

```
+---------------------------------------------------------------------------------+
|                       ARCHITECTURAL EVOLUTION TOWARD SPEECH MCP                 |
+---------------------------------------------------------------------------------+
|  PARADIGM           | IMPLEMENTATION MECHANISM       | ARCHITECTURAL LIMITATION |
+---------------------+--------------------------------+--------------------------+
|  Episode 17         | Multimodal Model Inference     | Expensive GPU inference; |
|  (Generative Audio) | (`gpt-4o-mini-tts`)            | stochastic acoustic drift|
+---------------------+--------------------------------+--------------------------+
|  Episode 18         | Standalone Speech SDK          | Client app must write    |
|  (Client Speech SDK)| (`SpeechSynthesizer`)          | manual audio I/O code    |
+---------------------+--------------------------------+--------------------------+
|  Episode 19         | Server-Side Azure Speech       | Zero client plumbing; any|
|  (Speech MCP Server)| MCP Server                     | text model can listen &  |
|                     |                                | speak via standardized MCP|
+---------------------------------------------------------------------------------+
```

```
                       SPEECH MCP RUNTIME ARCHITECTURE
                                      |
[ USER PROMPT: "Synthesize voicemail greeting" ]
                   |
                   v
+-----------------------------------------------------------------------+
|  FOUNDRY AGENT (Text Reasoning Core)                                  |
|  - Determines speech synthesis tool invocation is required            |
|  - Calls Azure Speech MCP Server via standardized protocol            |
+-----------------------------------------------------------------------+
                   |
                   v
+-----------------------------------------------------------------------+
|  AZURE SPEECH MCP SERVER                                              |
|  - Synthesizes neural audio bytes (`en-US-SoniaNeural`)                |
|  - Cannot pass large binary audio files through LLM token context!    |
|  - Writes binary MP3/WAV directly to Azure Blob Storage               |
+-----------------------------------------------------------------------+
                   |
                   v
+-----------------------------------------------------------------------+
|  AZURE BLOB STORAGE CONTAINER (SAS URL Authorized)                   |
|  - Persists binary audio files in cloud bucket                        |
|  - Returns accessible SAS download link to Speech MCP server          |
+-----------------------------------------------------------------------+
                   |
                   v
+-----------------------------------------------------------------------+
|  FINAL CLIENT RESPONSE                                                |
|  - Agent responds with natural language summary and audio download URI|
+-----------------------------------------------------------------------+
```

---

## 2. The Mandatory Storage Prerequisite: Why Blob Storage is Required

* **The Binary Payload Problem:** Unlike text analytics (Episode 16), which exchange small JSON strings, speech synthesis and transcription generate megabytes of binary acoustic waveforms (`audio/wav`, `audio/mpeg`).
* **Token Context Exclusion:** LLM chat completion endpoints cannot transmit large binary media streams through context windows.
* **The Shared Access Signature (SAS) Bridge:**
  * The Azure Speech MCP server requires a dedicated **Azure Blob Storage container**.
  * Access is delegated via a **Container-level Shared Access Signature (SAS) URL**.
  * The SAS token must grant explicit permissions: **Add**, **Create**, **Write**, and **List**.

---

## 3. Configuration Walkthrough: Storage & Portal Setup

### 3.1 Provisioning the Storage Bucket in Azure Portal
1. **Create Storage Account:** Deploy a standard General Purpose v2 (or Blob) storage account in the same region as the Foundry resource (e.g., `demo4790storage`).
2. **Create Container:** Navigate to **Containers > Add Container** named `files`.
3. **Generate Container SAS Token:**
   * Select container > **Shared access tokens**.
   * Permissions required: Check **Read**, **Add**, **Create**, **Write**, and **List**.
   * Set appropriate expiration window and click **Generate SAS token and URL**.
   * Copy the full **Blob SAS URL** (includes base container URI + `?sp=racwl&st=...`).

### 3.2 Binding the Speech MCP Tool in Foundry Portal
1. In `ai.azure.com`, navigate to **Build > Agents > Tools > Catalog**.
2. Select **Azure Speech MCP server** and click **Create**.
3. Supply required infrastructure parameters:
   * **Resource Container:** `<resource-name>-resource`
   * **Authentication:** Azure AI Services Key or Entra ID.
   * **Storage Location:** Paste the complete Container SAS URL.
4. Open target agent, attach the new tool, and configure **Auto-approve all tools**.

---

## 4. Implementation Walkthrough: Programmatic Client Invocation

```python
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

# 1. Initialize Foundry Project Client
project_client = AIProjectClient(
    endpoint=os.environ["AZURE_AI_PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential()
)

openai_client = project_client.get_openai_client()

# 2. Ingest Request Requiring Audio Synthesis
prompt = (
    "Please synthesize the following Shakespeare quote using Sonia's neural voice: "
    "'Better a witty fool than a foolish wit.' Provide the audio download link."
)

# 3. Dispatch Query to Server-Side Speech Agent
response = openai_client.responses.create(
    model="gpt-4.1",
    extra_body={
        "agent_reference": {
            "name": "Speech Agent"
        }
    },
    input=prompt
)

# 4. Extract Synthesized Output and Blob SAS URL
print(f"Agent > {response.output_text}")
```

---

## 5. Summary & Verification Checklist

### 5.1 Key Takeaways

* **Decoupled Multimodal Capabilities:** The Azure Speech MCP server allows text-only language models to transcribe and synthesize speech without multimodal weights or client-side SDK code.
* **Mandatory Binary Storage:** An Azure Blob Storage container authorized via a Shared Access Signature (SAS) URL is mandatory to persist synthesized audio outputs and host inbound audio files.
* **Container SAS Permissions:** The SAS token must include **Add**, **Create**, **Write**, and **List** permissions to allow the server-side MCP runtime to write and locate audio files.
* **Thin Client Footprint:** Applications interact with speech-enabled agents through the exact same `responses.create(extra_body={"agent_reference": ...})` interface used for text agents.

### 5.2 Practical Verification Checklist

| Status | Verification Step | Expected Outcome |
| :---: | :--- | :--- |
| [ ] | Deploy Storage Container | Dedicated blob container (e.g., `files`) provisioned in Azure Storage. |
| [ ] | Generate Valid SAS Token | Container SAS URL contains `Add`, `Create`, `Write`, and `List` permissions. |
| [ ] | Register Speech MCP Tool | Tool successfully saved in Foundry portal with valid resource key and SAS URL. |
| [ ] | Attach to Agent | Target agent has Azure Speech MCP server enabled with auto-approval active. |
| [ ] | Execute Synthesis Request | Agent successfully invokes tool and returns accessible blob download URL for generated WAV/MP3. |
| [ ] | Execute Transcription Request | Agent accepts remote audio blob link and outputs accurate transcribed text. |
