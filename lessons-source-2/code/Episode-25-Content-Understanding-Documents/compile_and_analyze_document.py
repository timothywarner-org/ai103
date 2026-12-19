"""
AI-103 Episode 25: Code-First Document Content Understanding & Confidence Gating
Compiles custom document schema and analyzes binary document with confidence thresholds.
"""

import os
import sys
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from tabulate import tabulate

load_dotenv()

CONFIDENCE_THRESHOLD = 0.90

INVOICE_SCHEMA_DEFINITION = {
    "baseAnalyzerId": "prebuilt-document",
    "models": {
        "chat": "gpt-4.1",
        "embedding": "text-embedding-3-large"
    },
    "fieldSchema": {
        "fields": {
            "invoice_id": {"type": "string", "description": "Invoice number or billing identifier."},
            "invoice_date": {"type": "date", "description": "Date invoice was issued."},
            "customer_name": {"type": "string", "description": "Name of customer or recipient."},
            "total_quantity": {"type": "number", "description": "Sum of all individual item quantities ordered."},
            "total_due": {"type": "number", "description": "Final balance or total due amount in USD."}
        }
    }
}

def main() -> None:
    endpoint = os.getenv("AZURE_CONTENT_UNDERSTANDING_ENDPOINT")
    analyzer_id = os.getenv("AZURE_DOCUMENT_ANALYZER_ID", "invoice-analyzer-v1")

    if not endpoint:
        print("[ERROR] AZURE_CONTENT_UNDERSTANDING_ENDPOINT is not set in .env")
        sys.exit(1)

    print("=" * 70)
    print("  AI-103 Episode 25: Code-First Document Analysis & Confidence Gating")
    print("=" * 70)

    sample_doc = "sample_invoice.txt"
    with open(sample_doc, "rb") as f:
        doc_bytes = f.read()

    print(f"Connecting to: {endpoint}")
    print(f"Target Analyzer: '{analyzer_id}'\n")

    try:
        from azure.ai.contentunderstanding import ContentUnderstandingClient

        client = ContentUnderstandingClient(endpoint=endpoint, credential=DefaultAzureCredential())

        # Step 1: Code-First Analyzer Compilation
        print(f"[1/2] Registering/Compiling Custom Schema for '{analyzer_id}'...")
        compile_poller = client.begin_create_analyzer(
            analyzer_id=analyzer_id,
            definition=INVOICE_SCHEMA_DEFINITION,
            allow_replace=True
        )
        compiled = compile_poller.result()
        print(f"✓ Analyzer compiled successfully: {compiled.analyzer_id}")

        # Step 2: Ingest Binary Document
        print(f"\n[2/2] Ingesting '{sample_doc}' ({len(doc_bytes)} bytes)...")
        analysis_poller = client.begin_analyze_binary(
            analyzer_id=analyzer_id,
            binary_data=doc_bytes
        )
        analysis_res = analysis_poller.result()

        # Step 3: Confidence Score Gate
        fields = analysis_res.contents[0].fields
        table_rows = []

        for field_name, field_obj in fields.items():
            val = field_obj.value
            conf = field_obj.confidence if field_obj.confidence is not None else 1.0
            gate = "AUTOMATED" if conf >= CONFIDENCE_THRESHOLD else "HUMAN_REVIEW_REQUIRED"
            table_rows.append([field_name, val, f"{conf:.2f}", gate])

        print("\n" + "=" * 70)
        print(f"  EXTRACTION RESULTS (Confidence Gate Threshold >= {CONFIDENCE_THRESHOLD})")
        print("=" * 70)
        print(tabulate(table_rows, headers=["Field", "Extracted Value", "Confidence", "Action Gate"], tablefmt="github"))

    except Exception as exc:
        print(f"Document analysis failed or endpoint not available: {exc}")

if __name__ == "__main__":
    main()
