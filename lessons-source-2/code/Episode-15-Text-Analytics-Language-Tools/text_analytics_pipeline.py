"""
AI-103 Episode 15: Azure AI Language Service Pipeline
Demonstrates Language Detection, Named Entity Recognition (NER), and PII Redaction.
"""

import os
import sys
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.textanalytics import TextAnalyticsClient

load_dotenv()

def main() -> None:
    endpoint = os.getenv("AZURE_LANGUAGE_ENDPOINT")

    if not endpoint:
        print("[ERROR] AZURE_LANGUAGE_ENDPOINT is not set in .env")
        sys.exit(1)

    print("=" * 65)
    print("  AI-103 Episode 15: Azure AI Language Tools Pipeline")
    print("=" * 65)

    client = TextAnalyticsClient(endpoint=endpoint, credential=DefaultAzureCredential())

    sample_document = (
        "I stayed at Contoso Grand Hotel in Seattle last Friday with my colleague Pierre Dupont. "
        "The front desk manager, Alice Smith, resolved my billing dispute immediately. "
        "You can reach me at john.doe@email.com or 555-0199. My employee badge ID is EMP-99214."
    )

    print(f"\n[Raw Document]:\n\"{sample_document}\"\n")

    # 1. Language Detection
    print("--- 1. Language Detection ---")
    lang_res = client.detect_language(documents=[sample_document])[0]
    print(f"Language Detected: {lang_res.primary_language.name} (ISO-639: {lang_res.primary_language.iso6391_name})")
    print(f"Confidence Score:  {lang_res.primary_language.confidence_score}\n")

    # 2. Named Entity Recognition (NER)
    print("--- 2. Named Entity Recognition (NER) ---")
    entities_res = client.recognize_entities(documents=[sample_document])[0]
    for entity in entities_res.entities:
        print(f" - [{entity.category}] {entity.text} (Confidence: {entity.confidence_score:.2f})")

    # 3. PII Detection & Redaction
    print("\n--- 3. Personally Identifiable Information (PII) Redaction ---")
    pii_res = client.recognize_pii_entities(documents=[sample_document])[0]
    print("Identified PII Elements:")
    for pii in pii_res.entities:
        print(f" - [{pii.category}] {pii.text}")

    print(f"\nSanitized / Scrubbed Output:\n\"{pii_res.redacted_text}\"\n")

if __name__ == "__main__":
    main()
