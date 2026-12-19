# AI-103 Episode 21: Translate Text and Speech with Microsoft Foundry Tools

> **Measurable Learning Objective:** By the end of this guide, you will be able to contrast semantic translation with script transliteration, connect to Azure AI Translator using `TextTranslationClient`, execute multilingual text translations across 130+ languages, configure real-time audio translation pipelines using `SpeechTranslationConfig` and `TranslationRecognizer`, and synthesize simultaneous multi-language voice outputs.

---

## 1. Architectural Strategy: Dedicated Translators vs. Generative LLMs

While Large Language Models can translate common languages, enterprise applications utilize dedicated Azure AI Translation tools for distinct operational advantages:

```
+---------------------------------------------------------------------------------+
|                       AZURE AI TRANSLATOR VS. GENERAL LLMS                      |
+---------------------------------------------------------------------------------+
|  DIMENSION          | AZURE AI TRANSLATOR TOOLS     | GENERAL-PURPOSE LLMS      |
+---------------------+-------------------------------+---------------------------+
|  Global Language    | Standardized support for      | Skewed heavily toward top |
|  Coverage           | 130+ regional languages       | high-resource web dialects|
+---------------------+-------------------------------+---------------------------+
|  Vocabulary         | 100% deterministic glossaries;| Hallucinated phrasing;    |
|  Consistency        | exact term-to-term mapping    | stylistic drift over turns|
+---------------------+-------------------------------+---------------------------+
|  Script Conversion  | Native `transliterate` API for| Requires complex phonetic |
|                     | phonetic alphabet swaps       | prompt instructions       |
+---------------------+-------------------------------+---------------------------+
|  Audio Translation  | Direct speech-to-speech       | Requires multi-model STT  |
|                     | translation streaming         | -> LLM -> TTS pipeline    |
+---------------------+-------------------------------+---------------------------+
```

---

## 2. Text Translation: Semantic Translation vs. Script Transliteration

```
                          AZURE TRANSLATOR TEXT CAPABILITIES
                                          |
         +--------------------------------+--------------------------------+
         |                                                                 |
         v                                                                 v
[ SEMANTIC TRANSLATION (`translate`) ]                     [ PHONETIC TRANSLITERATION (`transliterate`) ]
  * Converts semantic meaning between languages.              * Converts alphabet / script systems.
  * Example: English "Hello" -> French "Bonjour"              * Preserves sounds for easier pronunciation.
  * Preserves context, grammar, and intent.                   * Example: Cyrillic "Привет" -> Latin "Privet"
```

---

## 3. Speech Translation Architecture (`azure-cognitiveservices-speech`)

Speech translation converts spoken audio from a source language directly into text or synthetic voice in one or more target languages:

```
+------------------+         +-------------------------------+         +---------------------+
| INBOUND AUDIO    | ------> | `TranslationRecognizer`       | ------> | `result.translations|
| (English Speech) |         | - Source: en-US               |         |  ["fr"] = "Bonjour" |
|                  |         | - Targets: fr, es, hi         |         |  ["es"] = "Hola"    |
+------------------+         +-------------------------------+         +---------------------+
                                                                                  |
                                            +-------------------------------------+
                                            |
                                            v
+---------------------------------------------------------------------------------------+
|                       MULTI-LANGUAGE SYNTHESIS PIPELINE                               |
|  - Loop through target translations dictionary:                                       |
|    * Target 'fr': SpeechSynthesizer(voice="fr-FR-HenriNeural").speak_text(...)        |
|    * Target 'es': SpeechSynthesizer(voice="es-ES-ElviraNeural").speak_text(...)       |
|    * Target 'hi': SpeechSynthesizer(voice="hi-IN-SwaraNeural").speak_text(...)        |
+---------------------------------------------------------------------------------------+
```

### 3.1 Synthesis Strategies
* **Event-Based (Real-Time 1:1 Dialogue):** Translates incoming audio stream dynamically and immediately flushes synthesized foreign-language audio frames to speakers (e.g., live international conference translation).
* **Manual Multi-Language Synthesis (1:N Broadcast):** Recognizer captures speech once; client extracts multiple language strings simultaneously and drives separate synthesizers to produce localized audio assets.

---

## 4. Implementation Walkthrough

### 4.1 Text Translation & Transliteration (`azure-ai-translation-text`)

```python
import os
from azure.identity import DefaultAzureCredential
from azure.ai.translation.text import TextTranslationClient
from azure.ai.translation.text.models import InputTextItem

# 1. Initialize Client
endpoint = os.environ["AZURE_TRANSLATOR_ENDPOINT"] # https://<res>.cognitiveservices.azure.com/
credential = DefaultAzureCredential()
client = TextTranslationClient(endpoint=endpoint, credential=credential)

# 2. Inspect Supported Language Catalog
languages = client.get_supported_languages(scope="translation")
print(f"[Languages Supported for Translation]: {len(languages.translation)}")

# 3. Execute Semantic Translation to Multiple Target Languages
input_documents = [InputTextItem(text="Welcome to Contoso Pay. Your account is verified.")]
target_languages = ["fr", "es", "de"]

translation_results = client.translate(
    content=input_documents,
    to=target_languages,
    from_parameter="en"
)

print("\n--- Semantic Translations ---")
for res in translation_results[0].translations:
    print(f"[{res.to}]: {res.text}")

# 4. Execute Phonetic Transliteration (Alphabet Script Swap)
# Example: Transliterate Japanese Hiragana/Katakana to Latin Romaji
script_input = [InputTextItem(text="こんにちは")] # "Konnichiwa" in Japanese Hiragana
translit_results = client.transliterate(
    content=script_input,
    language="ja",
    from_script="Jpan",
    to_script="Latn"
)

print("\n--- Phonetic Transliteration ---")
print(f"Latin Script: {translit_results[0].text}")
```

### 4.2 Multi-Target Speech Translation Pipeline

```python
import os
import azure.cognitiveservices.speech as speechsdk
from azure.cognitiveservices.speech.translation import (
    SpeechTranslationConfig,
    TranslationRecognizer
)

endpoint = os.environ["AZURE_SPEECH_ENDPOINT"]
api_key = os.environ["AZURE_SPEECH_KEY"]

# 1. Configure Speech Translation Ingress
trans_config = SpeechTranslationConfig(subscription=api_key, endpoint=endpoint)
trans_config.speech_recognition_language = "en-US"

# Add multiple simultaneous output target languages
trans_config.add_target_language("fr")
trans_config.add_target_language("es")

audio_input = speechsdk.audio.AudioConfig(filename="audio/english_welcome.wav")
recognizer = TranslationRecognizer(translation_config=trans_config, audio_config=audio_input)

print("[Translating English audio stream...]")
result = recognizer.recognize_once()

if result.reason == speechsdk.ResultReason.TranslatedSpeech:
    print(f"Original Transcript: {result.text}")
    print(f"French Translation:  {result.translations['fr']}")
    print(f"Spanish Translation: {result.translations['es']}")

    # 2. Synthesize Translated French Audio to Speaker
    speech_config = speechsdk.SpeechConfig(subscription=api_key, endpoint=endpoint)
    speech_config.speech_synthesis_voice_name = "fr-FR-HenriNeural"
    french_synthesizer = speechsdk.SpeechSynthesizer(speech_config=speech_config)
    french_synthesizer.speak_text(result.translations["fr"])
```

---

## 5. Summary & Verification Checklist

### 5.1 Key Takeaways

* **Deterministic Localization:** Azure AI Translator provides exact vocabulary control across 130+ languages without prompt drift or token inflation.
* **Semantic vs. Script:** Use `translate()` to preserve meaning between languages; use `transliterate()` to map words phonetically into readable Latin or regional scripts.
* **1:N Speech Translation:** `SpeechTranslationConfig.add_target_language()` allows a single spoken English phrase to be translated into multiple distinct languages simultaneously.
* **Topic 3 Synthesis:** In Topic 3, we engineered apps and agents to understand text (Language Service & MCP), speak and listen (Multimodal audio & Speech SDK), stream in real-time (Voice Live), and communicate across linguistic boundaries (Translator).

### 5.2 Practical Verification Checklist

| Status | Verification Step | Expected Outcome |
| :---: | :--- | :--- |
| [ ] | Connect Translator Client | `TextTranslationClient` authenticates cleanly via Entra ID token provider. |
| [ ] | Multi-Target Text Translation | Single English string translated into French, Spanish, and German in one call. |
| [ ] | Execute Transliteration | Foreign script (e.g., Japanese or Cyrillic) successfully transliterated into Latin characters. |
| [ ] | Configure Speech Translation | `SpeechTranslationConfig` initialized with source `en-US` and target `fr`, `es`. |
| [ ] | Process Audio File | `TranslationRecognizer.recognize_once()` returns populated `result.translations` dictionary. |
| [ ] | Localized Voice Synthesis | Translated text played back via matching regional neural voice (e.g., `fr-FR-HenriNeural`). |
