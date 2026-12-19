# Episode 21: Translate Text and Speech with Microsoft Foundry Tools

## Overview
This module demonstrates multilingual localization across text and speech:
1. **Semantic Text Translation**: Uses `TextTranslationClient` to translate source text into multiple target languages (`fr`, `es`, `de`) simultaneously.
2. **Phonetic Script Transliteration**: Converts alphabet scripts (e.g., Japanese Hiragana/Katakana or Russian Cyrillic into readable Latin characters).
3. **Multi-Target Speech Translation**: Configures `SpeechTranslationConfig` with multiple destination languages and demonstrates synchronized speech transcription and translated playback.

---

## Setup & Configuration

1. Navigate to this directory:
   ```bash
   cd /Users/sev1pi/Downloads/transcripts/AI-103/code/Episode-21-Translate-Text-and-Speech
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure `.env`:
   ```bash
   cp .env.example .env
   ```
   Set your Translator and Speech service endpoints:
   ```ini
   AZURE_TRANSLATOR_ENDPOINT=https://<your-resource-name>.cognitiveservices.azure.com/
   AZURE_SPEECH_KEY=your_speech_key_here
   AZURE_SPEECH_REGION=eastus2
   ```

---

## Running the Translation Demo

Execute the script:
```bash
python translation_demo.py
```

### Demonstrations Included
- **Part 1**: Multilingual semantic translation of passenger notices.
- **Part 2**: Transliteration of non-Latin script into Latin Romaji.
- **Part 3**: Multi-target speech translation configuration for simultaneous French, Spanish, and German output.
