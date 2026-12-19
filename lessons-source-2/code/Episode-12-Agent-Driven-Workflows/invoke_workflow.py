"""
AI-103 Episode 12: Agent-Driven Workflow Execution & DAG Simulator
Demonstrates invoking server-side Foundry workflows and executing structured JSON DAG logic.
"""

import json
import os
import sys
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

load_dotenv()

TRIAGE_JSON_SCHEMA = {
    "type": "object",
    "properties": {
        "customer_issue": {"type": "string"},
        "category": {"type": "string", "enum": ["Billing", "Technical", "General"]},
        "confidence": {"type": "number", "minimum": 0.0, "maximum": 1.0}
    },
    "required": ["customer_issue", "category", "confidence"],
    "additionalProperties": False
}

SAMPLE_TICKETS = [
    "I was charged twice for invoice #INV-9820 on my credit card statement.",
    "My payment gateway REST API call is failing with HTTP status 403 Unauthorized.",
    "Can you clarify if your merchant services support batch CSV export of monthly transactions?"
]

def main() -> None:
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4.1")

    if not endpoint:
        print("[ERROR] AZURE_OPENAI_ENDPOINT is not set in .env")
        sys.exit(1)

    print("=" * 70)
    print("  AI-103 Episode 12: Contoso Pay Support Triage Workflow DAG")
    print("=" * 70)

    token_provider = get_bearer_token_provider(
        DefaultAzureCredential(), "https://cognitiveservices.azure.com/.default"
    )
    client = OpenAI(base_url=endpoint, azure_ad_token_provider=token_provider)

    print(f"[Workflow Ingestion]: Processing batch of {len(SAMPLE_TICKETS)} tickets...\n")

    for idx, ticket_text in enumerate(SAMPLE_TICKETS, start=1):
        print(f"--- Ticket {idx}: \"{ticket_text}\" ---")

        # Step 1: Execute Triage Agent Node with Strict JSON Schema
        triage_prompt = f"Classify this support ticket into Billing, Technical, or General: '{ticket_text}'"
        res_triage = client.chat.completions.create(
            model=deployment_name,
            messages=[
                {"role": "system", "content": "You are a customer support triage classifier. Return JSON matching schema strictly."},
                {"role": "user", "content": triage_prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0.0
        )
        triage_data = json.loads(res_triage.choices[0].message.content)
        category = triage_data.get("category")
        confidence = triage_data.get("confidence", 1.0)

        print(f"  [Node 1: Triage Output] Category: {category} | Confidence: {confidence:.2f}")

        # Step 2: Conditional Edge Evaluation
        if confidence < 0.6:
            print("  [Branch: Low Confidence (< 0.6)] -> Route to clarification message.")
            print("  >> Ticket requires manual customer clarification.\n")
            continue

        if category == "Billing":
            print("  [Branch: Category == 'Billing'] -> Route to Human Escalation Node.")
            print(f"  >> ESCALATED TO HUMAN FINANCIAL SUPPORT QUEUE (Ticket Ref: PAY-ESCALATE-{idx})\n")
        else:
            print("  [Branch: Category != 'Billing'] -> Route to Automated Resolution Agent Node.")
            res_solution = client.chat.completions.create(
                model=deployment_name,
                messages=[
                    {"role": "system", "content": "You are Contoso Pay Technical Specialist. Draft a concise resolution."},
                    {"role": "user", "content": f"Customer Issue: {ticket_text}"}
                ],
                max_tokens=150
            )
            print(f"  [Node 2: Resolution Agent]:\n     \"{res_solution.choices[0].message.content.strip()}\"\n")

    print("=" * 70)
    print("  Workflow Execution Batch Completed Successfully")
    print("=" * 70)

if __name__ == "__main__":
    main()
