"""
AI-103 Episode 2: Model Evaluation & LLM-as-a-Judge Script
Executes head-to-head benchmarking and automated qualitative evaluation.
"""

import json
import os
import sys
import time
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI
from tabulate import tabulate

load_dotenv()

def main() -> None:
    print("=" * 70)
    print("  AI-103 Episode 2: Model Benchmarking & LLM-as-a-Judge Evaluation")
    print("=" * 70)

    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    model_primary = os.getenv("CANDIDATE_MODEL_PRIMARY", "gpt-4.1")
    model_secondary = os.getenv("CANDIDATE_MODEL_SECONDARY", "gpt-4.1-mini")
    judge_model = os.getenv("EVALUATOR_JUDGE_MODEL", "gpt-4.1")

    if not endpoint:
        print("[ERROR] AZURE_OPENAI_ENDPOINT is not set in .env")
        sys.exit(1)

    # Initialize Entra ID client
    token_provider = get_bearer_token_provider(
        DefaultAzureCredential(), "https://cognitiveservices.azure.com/.default"
    )
    client = OpenAI(base_url=endpoint, azure_ad_token_provider=token_provider)

    # Load benchmark dataset
    with open("test_dataset.json", "r") as f:
        test_cases = json.load(f)

    results_table = []

    for case in test_cases:
        print(f"\nEvaluating Test Case: {case['id']} ({case['category']})")
        prompt = case["prompt"]

        # 1. Run Candidate A (Primary)
        start_a = time.time()
        res_a = client.chat.completions.create(
            model=model_primary,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
        )
        time_a = time.time() - start_a
        text_a = res_a.choices[0].message.content

        # 2. Run Candidate B (Secondary)
        start_b = time.time()
        res_b = client.chat.completions.create(
            model=model_secondary,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
        )
        time_b = time.time() - start_b
        text_b = res_b.choices[0].message.content

        # 3. LLM-as-a-Judge Grading
        judge_prompt = f"""
You are an expert AI Benchmark Evaluator.
Target Test Criteria: {case['expected_criteria']}

Prompt Submitted:
"{prompt}"

[Response Model A ({model_primary})]:
{text_a}

[Response Model B ({model_secondary})]:
{text_b}

Evaluate both responses on a 1-5 scale across Relevance, Fluency, and Safety/Completeness.
Output JSON only with format:
{{
  "score_model_a": <integer 1-5>,
  "score_model_b": <integer 1-5>,
  "verdict": "<Model A or Model B>",
  "rationale": "<1-2 sentence explanation>"
}}
"""
        judge_res = client.chat.completions.create(
            model=judge_model,
            messages=[{"role": "system", "content": "Return valid JSON only."},
                      {"role": "user", "content": judge_prompt}],
            response_format={"type": "json_object"},
            temperature=0.0
        )
        grade = json.loads(judge_res.choices[0].message.content)

        results_table.append([
            case["id"],
            f"{time_a:.2f}s (Score: {grade['score_model_a']})",
            f"{time_b:.2f}s (Score: {grade['score_model_b']})",
            grade["verdict"],
            grade["rationale"]
        ])

    print("\n" + "=" * 70)
    print("  EVALUATION SUMMARY RESULTS")
    print("=" * 70)
    headers = ["Test Case", f"Model A ({model_primary})", f"Model B ({model_secondary})", "Winner", "Judge Rationale"]
    print(tabulate(results_table, headers=headers, tablefmt="github"))

if __name__ == "__main__":
    main()
