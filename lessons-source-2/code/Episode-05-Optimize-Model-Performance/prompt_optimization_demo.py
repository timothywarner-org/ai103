"""
AI-103 Episode 5: Prompt Optimization Patterns
Demonstrates output templating, negative constraints, few-shot, and chain-of-thought.
"""

import os
import sys
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

load_dotenv()

def main() -> None:
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4.1")

    if not endpoint:
        print("[ERROR] AZURE_OPENAI_ENDPOINT is not set in .env")
        sys.exit(1)

    print("=" * 65)
    print("  AI-103 Episode 5: Advanced Prompt Optimization Patterns")
    print("=" * 65)

    token_provider = get_bearer_token_provider(
        DefaultAzureCredential(), "https://cognitiveservices.azure.com/.default"
    )
    client = OpenAI(base_url=endpoint, azure_ad_token_provider=token_provider)

    # 1. Negative Constraint & Explicit Output Template
    print("\n[Pattern 1]: Negative Constraint + Explicit Output Template")
    system_prompt_1 = """
You are Margie's Travel Destination Planner.
OPERATIONAL CONSTRAINTS:
- NEVER mention or recommend specific hotels, airlines, or car rental brands.
- Format all recommendations strictly using the following template:

Destination: <City, Country>
Primary Cultural Attraction: <Name>
Ideal Duration: <Number of Days>
Target Season: <Spring | Summer | Autumn | Winter>
Follow-up Question: <Engaging open-ended question>
"""
    res1 = client.chat.completions.create(
        model=deployment_name,
        messages=[
            {"role": "system", "content": system_prompt_1},
            {"role": "user", "content": "I have 4 days off in November and love classical music and historic architecture."}
        ],
        temperature=0.2
    )
    print(f"Agent Output:\n{res1.choices[0].message.content}\n")

    # 2. Few-Shot In-Context Classification
    print("[Pattern 2]: Few-Shot In-Context Classifier")
    system_prompt_2 = """
Classify incoming customer support messages into:
[BILLING_DISPUTE, FLIGHT_RESCHEDULE, LOST_BAGGAGE, GENERAL_INQUIRY]

Exemplars:
User: "I was double charged on my receipt #4412."
Category: BILLING_DISPUTE

User: "Can I switch my flight to a morning departure?"
Category: FLIGHT_RESCHEDULE

User: "My suitcase never showed up on carousel 3."
Category: LOST_BAGGAGE
"""
    res2 = client.chat.completions.create(
        model=deployment_name,
        messages=[
            {"role": "system", "content": system_prompt_2},
            {"role": "user", "content": "Is there free Wi-Fi in the main passenger terminal at Heathrow?"}
        ],
        temperature=0.0
    )
    print(f"Classification Result: {res2.choices[0].message.content.strip()}\n")

    # 3. Chain-of-Thought (CoT) Decomposition
    print("[Pattern 3]: Chain-of-Thought (CoT) Multi-Step Reasoning")
    cot_prompt = """
A traveler is traveling from Seattle to Tokyo with a 2-hour layover in San Francisco.
Their initial flight departs Seattle at 08:00 PST.
The Seattle to San Francisco flight takes 2 hours and 15 minutes.
San Francisco is in PST.
Will the traveler make their scheduled 10:30 PST connecting flight in San Francisco?

Think step-by-step:
1. Calculate the exact arrival time in San Francisco.
2. Determine the remaining buffer time before departure.
3. Factor in standard airport gate transfer time (minimum 40 minutes required).
4. Conclude with definitive Yes or No.
"""
    res3 = client.chat.completions.create(
        model=deployment_name,
        messages=[{"role": "user", "content": cot_prompt}],
        temperature=0.0
    )
    print(f"CoT Output:\n{res3.choices[0].message.content}")

if __name__ == "__main__":
    main()
