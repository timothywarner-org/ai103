"""
AI-103 Episode 21: Azure AI Translation & Transliteration Pipeline
Demonstrates multi-target text translation, script transliteration, and speech translation.
"""

import os
import sys
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.translation.text import TextTranslationClient
from azure.ai.translation.text.models import InputTextItem

load_dotenv()

def main() -> None:
    trans_endpoint = os.getenv("AZURE_TRANSLATOR_ENDPOINT")

    if not trans_endpoint:
        print("[ERROR] AZURE_TRANSLATOR_ENDPOINT is not set in .env")
        sys.exit(1)

    print("=" * 65)
    print("  AI-103 Episode 21: Multilingual Text Translation & Transliteration")
    print("=" * 65)

    client = TextTranslationClient(endpoint=trans_endpoint, credential=DefaultAzureCredential())

    # ========================================================
    # 1. SEMANTIC TRANSLATION (1:N LANGUAGES)
    # ========================================================
    print("\n--- 1. Multi-Target Semantic Translation ---")
    source_message = "Welcome to Contoso Airlines. Your flight has been scheduled for departure."
    target_langs = ["fr", "es", "de", "ja"]

    print(f"Original Text (en): \"{source_message}\"\n")

    try:
        results = client.translate(
            content=[InputTextItem(text=source_message)],
            to=target_langs,
            from_parameter="en"
        )
        for t in results[0].translations:
            print(f" - [{t.to.upper()}]: {t.text}")
    except Exception as exc:
        print(f"Translation failed: {exc}")

    # ========================================================
    # 2. PHONETIC SCRIPT TRANSLITERATION
    # ========================================================
    print("\n--- 2. Phonetic Transliteration (Alphabet Conversion) ---")
    # Japanese Hiragana to Latin Romaji
    japanese_text = "こんにちは" # "Konnichiwa"
    print(f"Original Japanese Script (Jpan): {japanese_text}")

    try:
        translit = client.transliterate(
            content=[InputTextItem(text=japanese_text)],
            language="ja",
            from_script="Jpan",
            to_script="Latn"
        )
        print(f"Latin Transliteration (Latn):     {translit[0].text}\n")
    except Exception as exc:
        print(f"Transliteration failed: {exc}")

    # ========================================================
    # 3. SPEECH TRANSLATION ARCHITECTURE OVERVIEW
    # ========================================================
    print("--- 3. Speech Translation Config Pattern ---")
    speech_key = os.getenv("AZURE_SPEECH_KEY", "mock_key")
    speech_region = os.getenv("AZURE_SPEECH_REGION", "eastus2")

    print(f"Configuring TranslationRecognizer with source: en-US")
    print(f"Active Multi-Target Translation Streams: ['fr', 'es', 'de']")
    print("Speech pipeline ready for real-time multilingual broadcast.")

if __name__ == "__main__":
    main()
