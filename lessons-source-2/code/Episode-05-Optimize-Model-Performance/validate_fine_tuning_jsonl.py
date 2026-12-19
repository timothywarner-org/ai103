"""
AI-103 Episode 5: Fine-Tuning JSONL Dataset Validator
Pre-flight verification script for Azure Foundry Supervised Fine-Tuning (SFT) corpora.
"""

import json
import sys

VALID_ROLES = {"system", "user", "assistant"}

def validate_jsonl(file_path: str) -> bool:
    print(f"[Auditing Fine-Tuning Corpus]: {file_path}")
    has_errors = False
    record_count = 0

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            for line_no, line in enumerate(f, start=1):
                line = line.strip()
                if not line:
                    continue

                record_count += 1
                try:
                    data = json.loads(line)
                except json.JSONDecodeError as exc:
                    print(f"  Line {line_no}: [JSON Syntax Error]: {exc}")
                    has_errors = True
                    continue

                if "messages" not in data or not isinstance(data["messages"], list):
                    print(f"  Line {line_no}: Missing top-level 'messages' list.")
                    has_errors = True
                    continue

                messages = data["messages"]
                if len(messages) < 2:
                    print(f"  Line {line_no}: Conversation must contain at least 2 turns (user + assistant).")
                    has_errors = True

                roles_present = []
                for msg_idx, msg in enumerate(messages):
                    if not isinstance(msg, dict):
                        print(f"  Line {line_no}, Turn {msg_idx}: Item is not an object.")
                        has_errors = True
                        continue

                    role = msg.get("role")
                    content = msg.get("content")

                    if role not in VALID_ROLES:
                        print(f"  Line {line_no}, Turn {msg_idx}: Invalid role '{role}'. Expected one of {VALID_ROLES}.")
                        has_errors = True

                    if not isinstance(content, str) or not content.strip():
                        print(f"  Line {line_no}, Turn {msg_idx}: Empty or non-string content for role '{role}'.")
                        has_errors = True

                    roles_present.append(role)

                # SFT must end with assistant response
                if roles_present and roles_present[-1] != "assistant":
                    print(f"  Line {line_no}: Final turn must be an 'assistant' completion.")
                    has_errors = True

    except Exception as exc:
        print(f"[FATAL]: Failed to read file: {exc}")
        return False

    if has_errors:
        print(f"\n✗ Validation FAILED. Please correct the reported schema violations above.")
        return False
    else:
        print(f"\n✓ Validation PASSED. Verified {record_count} valid multi-turn conversational records.")
        return True

if __name__ == "__main__":
    target_file = sys.argv[1] if len(sys.argv) > 1 else "sample_training_data.jsonl"
    success = validate_jsonl(target_file)
    sys.exit(0 if success else 1)
