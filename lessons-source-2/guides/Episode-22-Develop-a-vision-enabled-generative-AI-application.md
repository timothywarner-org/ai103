# AI-103 Episode 22: Develop a Vision-Enabled Generative AI Application

> **Measurable Learning Objective:** By the end of this guide, you will be able to deploy multimodal vision models (such as GPT-4.1) in Microsoft Foundry, construct multi-part prompt payloads containing text and visual inputs, contrast remote URL ingestion with local base64 Data URL encoding, and execute visual inference queries via the Responses API.

---

## 1. Architectural Strategy: Multimodal Vision Ingestion

* **Beyond Text Processing:** Human communication and operational workflows rely heavily on visual media—product photographs, architectural schematics, screenshots, and visual defect logs.
* **Multimodal Foundational Models:** Rather than maintaining a separate visual classification pipeline, multimodal models (e.g., `gpt-4.1`, `gpt-4o`) tokenize image pixels and linguistic tokens within a unified context window, enabling direct reasoning over visual artifacts.

```
+---------------------------------------------------------------------------------+
|                       IMAGE INGESTION ARCHITECTURAL PATTERNS                    |
+---------------------------------------------------------------------------------+
|  PATTERN            | PAYLOAD MECHANISM             | OPTIMAL USE CASE          |
+---------------------+-------------------------------+---------------------------+
|  1. Remote Image    | Public HTTPS URL or Azure     | Images pre-staged in cloud|
|     URL Reference   | Blob Storage SAS URL          | buckets or CDN endpoints  |
+---------------------+-------------------------------+---------------------------+
|  2. In-Memory       | Local disk binary converted to| Ephemeral uploads, camera |
|     Base64 Data URL | `data:image/jpeg;base64,...`  | captures, local UI frames |
+---------------------+-------------------------------+---------------------------+
```

```
                          MULTIMODAL PROMPT DISPATCH
                                      |
         +----------------------------+----------------------------+
         |                                                         |
         v                                                         v
[ TEXT INSTRUCTION COMPONENT ]                             [ VISUAL CONTENT COMPONENT ]
  - "Identify this produce and suggest                       - Option A: https://blob.../fruit.jpg
     recipes based on visual ripeness."                      - Option B: data:image/jpeg;base64,...
         |                                                         |
         +----------------------------+----------------------------+
                                      |
                                      v
+-----------------------------------------------------------------------+
|  MULTI-PART INPUT ARRAY: `[{"type": "text"}, {"type": "input_image"}]`|
+-----------------------------------------------------------------------+
                                      |
                                      v
+-----------------------------------------------------------------------+
|  MICROSOFT FOUNDRY MULTIMODAL MODEL (`gpt-4.1`)                       |
|  - Tokenizes visual patches and correlates with linguistic query      |
|  - Generates grounded, contextual natural language completion         |
+-----------------------------------------------------------------------+
```

---

## 2. API Ingestion Formats: ChatCompletions vs. Responses API

Both APIs support multi-part user messages containing text and image blocks:

### 2.1 ChatCompletions Multi-Part Payload
```python
response = client.chat.completions.create(
    model="gpt-4.1",
    messages=[
        {"role": "system", "content": "You are an expert grocery produce concierge."},
        {
            "role": "user",
            "content": [
                {"type": "text", "text": "What recipes can I make with this fruit?"},
                {"type": "image_url", "image_url": {"url": "https://contoso.com/produce/mango.jpg"}}
            ]
        }
    ]
)
```

### 2.2 Modern Responses API Multi-Part Payload
```python
response = client.responses.create(
    model="gpt-4.1",
    instructions="You are an expert grocery produce concierge.",
    input=[
        {
            "role": "user",
            "content": [
                {"type": "text", "text": "What recipes can I make with this fruit?"},
                {"type": "input_image", "image_url": f"data:image/jpeg;base64,{base64_string}"}
            ]
        }
    ]
)
```

---

## 3. Implementation Walkthrough: Visual Produce Classifier

```python
import base64
import os
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

# 1. Initialize Entra ID Client
credential = DefaultAzureCredential()
token_provider = get_bearer_token_provider(credential, "https://cognitiveservices.azure.com/.default")
client = OpenAI(base_url=os.environ["AZURE_OPENAI_ENDPOINT"], azure_ad_token_provider=token_provider)

# 2. Helper: Encode Local Image File to Base64 Data URL
def encode_image_to_data_url(file_path: str, mime_type: str = "image/jpeg") -> str:
    with open(file_path, "rb") as image_file:
        encoded_bytes = base64.b64encode(image_file.read()).decode("utf-8")
        return f"data:{mime_type};base64,{encoded_bytes}"

# 3. Read Mystery Image from Disk
local_image_path = "produce/mystery_fruit.jpg"
image_data_url = encode_image_to_data_url(local_image_path, mime_type="image/jpeg")

# 4. Dispatch Multi-Part Visual Inference Query
prompt_text = (
    "Identify the fruit shown in this image. Describe its flavor profile, "
    "ripeness indicators, and three culinary dessert recipes."
)

response = client.responses.create(
    model="gpt-4.1",
    instructions="You are a professional produce specialist and pastry chef.",
    input=[
        {
            "role": "user",
            "content": [
                {"type": "text", "text": prompt_text},
                {"type": "input_image", "image_url": image_data_url}
            ]
        }
    ]
)

# 5. Output Model Analysis
print(f"Agent > {response.output_text}")
```

---

## 4. Summary & Verification Checklist

### 4.1 Key Takeaways

* **Unified Context:** Multimodal models process images and text concurrently, eliminating disconnected image-tagging pre-processing steps.
* **Ingestion Options:** Pass remote HTTPS/SAS URLs when media is pre-staged in cloud storage; pass base64 Data URLs when handling local client files or camera streams.
* **Multi-Part Message Structure:** Always combine text and image objects within the same user turn message array.
* **Topic 4 Initiation:** Episode 22 kicks off Topic 4, establishing the baseline for visual perception before moving to image generation, document content understanding, and knowledge mining.

### 4.2 Practical Verification Checklist

| Status | Verification Step | Expected Outcome |
| :---: | :--- | :--- |
| [ ] | Deploy Multimodal Model | Verify target model deployment supports vision (e.g., `gpt-4.1`). |
| [ ] | Test Remote Image URL | Client query with remote URL successfully identifies subject (e.g., orange). |
| [ ] | Base64 Encoding Routine | Script converts local binary JPEG into valid RFC 2397 Data URL string. |
| [ ] | Multi-Part Payload Dispatch | `client.responses.create()` accepts combined text and image payload. |
| [ ] | Produce Identification Test | Model correctly classifies mystery fruit (e.g., dragon fruit) and generates recipes. |
| [ ] | Error Handling | Invalid image formats or corrupt base64 strings handled with informative exceptions. |
