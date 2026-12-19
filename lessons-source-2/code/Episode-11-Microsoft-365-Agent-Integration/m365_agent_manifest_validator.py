"""
AI-103 Episode 11: Microsoft 365 Teams App Manifest Pre-Flight Validator
Audits Teams app manifests against Microsoft schema and deployment guidelines.
"""

import json
import re
import sys

GUID_REGEX = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")

def validate_manifest(manifest_path: str) -> bool:
    print("=" * 65)
    print(f"  Auditing M365 Agent Manifest: {manifest_path}")
    print("=" * 65)

    errors = []

    try:
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)
    except Exception as exc:
        print(f"[FATAL]: JSON syntax error or unreadable file: {exc}")
        return False

    # Check Required Core Fields
    required_top_level = ["manifestVersion", "version", "id", "developer", "name", "description", "bots"]
    for field in required_top_level:
        if field not in manifest:
            errors.append(f"Missing mandatory top-level field: '{field}'")

    # Validate App ID GUID
    app_id = manifest.get("id", "")
    if not GUID_REGEX.match(app_id):
        errors.append(f"App ID '{app_id}' is not a valid Entra ID / Bot Service UUID/GUID.")

    # Validate Developer Metadata & Privacy HTTPS URLs
    dev = manifest.get("developer", {})
    for url_key in ["privacyUrl", "termsOfUseUrl", "websiteUrl"]:
        url_val = dev.get(url_key, "")
        if not url_val.startswith("https://"):
            errors.append(f"Developer {url_key} ('{url_val}') must use secure HTTPS protocol.")

    # Validate Bots Array
    bots = manifest.get("bots", [])
    if not isinstance(bots, list) or len(bots) == 0:
        errors.append("Manifest must declare at least one bot entry in the 'bots' list.")
    else:
        for idx, bot_entry in enumerate(bots):
            bot_id = bot_entry.get("botId", "")
            if not GUID_REGEX.match(bot_id):
                errors.append(f"Bot index {idx} has invalid 'botId' GUID: '{bot_id}'")
            scopes = bot_entry.get("scopes", [])
            if "personal" not in scopes and "team" not in scopes:
                errors.append(f"Bot index {idx} must declare at least 'personal' or 'team' scope.")

    if errors:
        print("\n✗ Pre-Publishing Audit FAILED:")
        for err in errors:
            print(f"  - {err}")
        return False
    else:
        print("\n✓ Pre-Publishing Audit PASSED:")
        print(f"  - App Name: {manifest.get('name', {}).get('full')}")
        print(f"  - Registered Bot GUID: {app_id}")
        print(f"  - Supported Scopes: {manifest.get('bots', [{}])[0].get('scopes')}")
        print("  - Status: Compliant for upload to M365 Admin Center / Teams App Store.")
        return True

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "teams_manifest.json"
    valid = validate_manifest(target)
    sys.exit(0 if valid else 1)
