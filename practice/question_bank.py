"""Load and validate reviewed practice content and scored forms."""

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
CATALOG = json.loads((CONTENT / "catalog.json").read_text(encoding="utf-8"))
DOMAINS = CATALOG["domains"]
VERSION = CATALOG["version"]
FORMS = CATALOG["forms"]
LEVELS = ("foundation", "applied", "challenge")
ASSESSMENTS = ("baseline", "checkpoint")
FORM_SIZE = sum(domain["questions"] for domain in DOMAINS.values())


def load_content():
    legacy = json.loads((ROOT / "bank.json").read_text(encoding="utf-8"))
    skills = {
        key: {**skill, "domain": "generative" if skill["lesson"] == "08" else "extraction", "legacy": True}
        for key, skill in legacy["skills"].items()
    }
    questions = [{**item, "bank_version": legacy["version"], "series": "pilot"} for item in legacy["questions"]]
    for path in sorted(CONTENT.glob("*/*.json")):
        lesson = json.loads(path.read_text(encoding="utf-8"))
        key = "lesson-" + lesson["lesson"]
        if key in skills or path.parent.name != lesson["domain"]:
            raise ValueError(f"Misplaced or duplicate lesson content: {path}")
        skills[key] = {name: lesson[name] for name in ("lesson", "label", "domain", "source")}
        questions.extend(
            {**item, "skill": key, "bank_version": VERSION, "series": "course"}
            for item in lesson["questions"]
        )
    return skills, questions


SKILLS, QUESTIONS = load_content()


def matches(skill, selection):
    metadata = SKILLS[skill]
    return selection in ("all", skill, "domain:" + metadata["domain"], "lesson:" + metadata["lesson"])


def validate_bank():
    families = set()
    ids = set()
    coverage = {form: Counter() for form in FORMS}
    lesson_counts = {form: Counter() for form in FORMS}
    practice_levels = {}
    course_lessons = {f"{number:02d}" for number in range(1, 19)}
    expected = {key: domain["questions"] for key, domain in DOMAINS.items()}
    for item in QUESTIONS:
        key = item["id"]
        choices = item["choices"]
        if (
            key in ids or item["family"] in families or item["skill"] not in SKILLS or item["level"] not in LEVELS
            or len(choices) != 4 or len(set(choices)) != 4 or not all(choices)
            or type(item["answer"]) is not int or not 0 <= item["answer"] < len(choices)
            or not item["prompt"] or not item["explanation"] or (item["pool"] == "practice" and not item["hint"])
        ):
            raise ValueError(f"Invalid or duplicate question: {key}")
        families.add(item["family"])
        ids.add(key)
        if item["series"] == "pilot":
            continue
        skill = SKILLS[item["skill"]]
        if item["pool"] == "practice":
            practice_levels.setdefault(skill["lesson"], set()).add(item["level"])
        elif item["pool"] in coverage:
            coverage[item["pool"]][skill["domain"]] += 1
            lesson_counts[item["pool"]][skill["lesson"]] += 1
        else:
            raise ValueError(f"Unknown course form for {key}: {item['pool']}")
    if set(practice_levels) != course_lessons or any(levels != set(LEVELS) for levels in practice_levels.values()):
        raise ValueError("Each lesson must have practice at every difficulty.")
    for form, counts in coverage.items():
        if counts != expected or set(lesson_counts[form]) != course_lessons:
            raise ValueError(f"Form {form} does not match the course blueprint: {counts}")
    for metadata in SKILLS.values():
        source = ROOT.parent / metadata["source"]
        if not source.is_file() or not source.resolve().is_relative_to((ROOT.parent / "lessons").resolve()):
            raise ValueError(f"Missing or invalid lesson source: {source}")
