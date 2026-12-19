"""
AI-103 Episode 14: Sequential Multi-Agent Orchestration Pipeline
Demonstrates state passing across specialized autonomous agents.
"""

import os
import sys
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

load_dotenv()

class SpecialistAgent:
    def __init__(self, name: str, role_instruction: str, client: OpenAI, model: str):
        self.name = name
        self.role_instruction = role_instruction
        self.client = client
        self.model = model

    def process(self, input_text: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": self.role_instruction},
                {"role": "user", "content": input_text}
            ],
            temperature=0.0
        )
        return response.choices[0].message.content.strip()

def main() -> None:
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4.1")

    if not endpoint:
        print("[ERROR] AZURE_OPENAI_ENDPOINT is not set in .env")
        sys.exit(1)

    print("=" * 65)
    print("  AI-103 Episode 14: Sequential Multi-Agent Pipeline")
    print("=" * 65)

    token_provider = get_bearer_token_provider(
        DefaultAzureCredential(), "https://cognitiveservices.azure.com/.default"
    )
    client = OpenAI(base_url=endpoint, azure_ad_token_provider=token_provider)

    # 1. Instantiate Specialized Agents
    agent_summarizer = SpecialistAgent(
        name="Summarizer",
        role_instruction="You are an objective summarizer. Condense user feedback into exactly ONE concise sentence.",
        client=client,
        model=deployment_name
    )

    agent_classifier = SpecialistAgent(
        name="Classifier",
        role_instruction="Classify the summarized feedback strictly into one of: 'Positive', 'Negative', 'Bug', or 'Feature_Request'. Output the category word only.",
        client=client,
        model=deployment_name
    )

    agent_action = SpecialistAgent(
        name="BacklogActionAgent",
        role_instruction="Based on the summary and category, draft a concrete product engineering ticket title and 1-sentence backlog justification.",
        client=client,
        model=deployment_name
    )

    # 2. Ingest Noisy Customer Feedback
    raw_feedback = (
        "I use the metrics dashboard every single day and it works well overall. "
        "However, when I work late at night, the bright white interface is blinding. "
        "If you added an automatic dark mode toggle, it would be much more comfortable."
    )

    print(f"\n[Raw Customer Input]:\n\"{raw_feedback}\"\n")

    # Step 1: Execute Summarizer
    summary_out = agent_summarizer.process(raw_feedback)
    print(f"[Stage 1 - {agent_summarizer.name} Output]:\n  \"{summary_out}\"\n")

    # Step 2: Execute Classifier
    category_out = agent_classifier.process(summary_out)
    print(f"[Stage 2 - {agent_classifier.name} Output]:\n  Category: {category_out}\n")

    # Step 3: Execute Backlog Action Agent
    combined_context = f"Summary: {summary_out}\nCategory: {category_out}"
    action_out = agent_action.process(combined_context)
    print(f"[Stage 3 - {agent_action.name} Output]:\n  {action_out}\n")

    print("=" * 65)
    print("  Sequential Pipeline Execution Complete")
    print("=" * 65)

if __name__ == "__main__":
    main()
