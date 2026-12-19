import json
import logging
import os
import random
import sqlite3
import time
import uuid
from contextlib import closing, contextmanager
from datetime import datetime, timezone
from pathlib import Path

from fsrs import Card, Rating, Scheduler

ROOT = Path(__file__).resolve().parent
DATA = Path(os.environ.get("AI103_PRACTICE_DATA", ROOT / ".data")).expanduser().resolve()
DATABASE = DATA / "practice.sqlite3"
BANK = json.loads((ROOT / "bank.json").read_text(encoding="utf-8"))
QUESTIONS = BANK["questions"]
SKILLS = BANK["skills"]
LEVELS = ("foundation", "applied", "challenge")
ASSESSMENTS = ("baseline", "checkpoint")
SCHEDULER = Scheduler(learning_steps=(), relearning_steps=())
LOG = logging.getLogger("ai103.practice")

SCHEMA = """
CREATE TABLE IF NOT EXISTS settings (
    id INTEGER PRIMARY KEY CHECK(id=1),
    target INTEGER NOT NULL CHECK(target BETWEEN 1 AND 100)
);
INSERT OR IGNORE INTO settings VALUES (1, 85);
CREATE TABLE IF NOT EXISTS sessions (
    id TEXT PRIMARY KEY,
    mode TEXT NOT NULL CHECK(mode IN ('practice','weak','baseline','checkpoint')),
    skill TEXT NOT NULL,
    level TEXT NOT NULL,
    timer TEXT NOT NULL CHECK(timer IN ('none','up','down')),
    started REAL NOT NULL,
    deadline REAL,
    finished REAL,
    reason TEXT,
    position INTEGER NOT NULL DEFAULT 0,
    requested INTEGER NOT NULL,
    target INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS items (
    session_id TEXT NOT NULL REFERENCES sessions(id),
    position INTEGER NOT NULL,
    question_id TEXT NOT NULL,
    family TEXT NOT NULL,
    skill TEXT NOT NULL,
    snapshot TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('unseen','seen','skipped','draft','answered')),
    choice INTEGER CHECK(choice BETWEEN 0 AND 3),
    hinted INTEGER NOT NULL DEFAULT 0 CHECK(hinted IN (0,1)),
    correct INTEGER CHECK(correct IN (0,1)),
    answered_at REAL,
    PRIMARY KEY (session_id, position),
    UNIQUE (session_id, family)
);
CREATE TABLE IF NOT EXISTS reviews (
    skill TEXT PRIMARY KEY,
    card TEXT NOT NULL,
    due REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS notes (
    skill TEXT PRIMARY KEY,
    body TEXT NOT NULL,
    updated REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY,
    at REAL NOT NULL,
    session_id TEXT REFERENCES sessions(id),
    event TEXT NOT NULL,
    details TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS answers_by_skill ON items(skill, answered_at);
"""


class UserError(Exception):
    pass


def validate_bank():
    families = set()
    counts = {"practice": 0, "baseline": 0, "checkpoint": 0}
    retake_counts = {}
    for item in QUESTIONS:
        assert item["family"] not in families, item["id"]
        assert item["skill"] in SKILLS and item["level"] in LEVELS, item["id"]
        assert len(set(item["choices"])) == 4 and "" not in item["choices"], item["id"]
        assert 0 <= item["answer"] < 4 and item["explanation"], item["id"]
        assert item["pool"] != "practice" or item["hint"], item["id"]
        families.add(item["family"])
        if item["pool"] == "retake":
            form = item["form"]
            assert isinstance(form, str) and form, item["id"]
            retake_counts[form] = retake_counts.get(form, 0) + 1
        else:
            counts[item["pool"]] += 1
    assert counts["practice"] >= 24 and counts["baseline"] == counts["checkpoint"] == 20, counts
    assert retake_counts and all(count == 20 for count in retake_counts.values()), retake_counts


def connect():
    db = sqlite3.connect(DATABASE, timeout=10, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    return db


def initialize():
    validate_bank()
    DATA.mkdir(parents=True, exist_ok=True)
    with closing(connect()) as db:
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version > 2:
            raise RuntimeError("This study database requires a newer version of the app.")
        db.execute("PRAGMA journal_mode=WAL")
        db.executescript(SCHEMA)
        db.execute("BEGIN IMMEDIATE")
        if "archived" not in {row["name"] for row in db.execute("PRAGMA table_info(sessions)")}:
            db.execute("ALTER TABLE sessions ADD COLUMN archived REAL")
        db.execute("DROP INDEX IF EXISTS assessment_once")
        db.execute(
            """CREATE UNIQUE INDEX IF NOT EXISTS active_assessment
               ON sessions(mode) WHERE mode IN ('baseline','checkpoint') AND archived IS NULL"""
        )
        db.execute("PRAGMA user_version=2")
        db.commit()
    LOG.info("startup", extra={"details": {"bank_version": BANK["version"], "questions": len(QUESTIONS)}})


@contextmanager
def transaction():
    with closing(connect()) as db:
        db.execute("BEGIN IMMEDIATE")
        try:
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise


def event(db, name, session_id=None, **details):
    db.execute(
        "INSERT INTO events(at,session_id,event,details) VALUES (?,?,?,?)",
        (time.time(), session_id, name, json.dumps(details)),
    )


def require(condition, message):
    if not condition:
        raise UserError(message)


def setting(db):
    return db.execute("SELECT target FROM settings WHERE id=1").fetchone()[0]


def get_session(db, sid):
    session = db.execute("SELECT * FROM sessions WHERE id=?", (sid,)).fetchone()
    require(session is not None, "This session could not be found.")
    return session


def get_items(db, sid):
    return db.execute("SELECT * FROM items WHERE session_id=? ORDER BY position", (sid,)).fetchall()


def recent_by_skill(db, skill):
    return db.execute(
        """SELECT i.correct,i.hinted FROM items i JOIN sessions s ON i.session_id=s.id
           WHERE i.skill=? AND i.status='answered' AND s.archived IS NULL
           ORDER BY i.answered_at DESC, i.session_id, i.position LIMIT 3""",
        (skill,),
    ).fetchall()


def skill_progress(db):
    now = time.time()
    progress = {}
    for skill, metadata in SKILLS.items():
        recent = recent_by_skill(db, skill)
        due = db.execute("SELECT due FROM reviews WHERE skill=?", (skill,)).fetchone()
        note = db.execute("SELECT body FROM notes WHERE skill=?", (skill,)).fetchone()
        gap = sum(int(row["correct"] == 0 or row["hinted"]) for row in recent)
        progress[skill] = {
            **metadata,
            "due": due["due"] if due else None,
            "due_now": bool(due and due["due"] <= now),
            "gap": gap,
            "recent": len(recent),
            "note": note["body"] if note else "",
        }
    return progress


def shown_families(db):
    return {row[0] for row in db.execute("SELECT family FROM items WHERE status <> 'unseen'")}


def fresh_assessment_questions(db, mode):
    assigned = {row[0] for row in db.execute(
        """SELECT i.family FROM items i JOIN sessions s ON i.session_id=s.id
           WHERE s.mode IN ('baseline','checkpoint')"""
    )}
    forms = {mode: []}
    for item in QUESTIONS:
        if item["pool"] == mode:
            forms[mode].append(item)
        elif item["pool"] == "retake":
            forms.setdefault(("retake", item["form"]), []).append(item)
    for candidates in forms.values():
        if all(item["family"] not in assigned for item in candidates):
            random.shuffle(candidates)
            return candidates
    return []


def choose_questions(db, mode, skill, level, count):
    if mode in ASSESSMENTS:
        return fresh_assessment_questions(db, mode)

    progress = skill_progress(db)
    exposed = shown_families(db)
    candidates = [
        item for item in QUESTIONS
        if item["pool"] == "practice"
        and (skill == "all" or item["skill"] == skill)
        and (level == "all" or item["level"] == level)
        and (item["family"] not in exposed or progress[item["skill"]]["due_now"])
    ]

    def priority(item):
        current = progress[item["skill"]]
        return (
            item["family"] in exposed,
            -(current["gap"] + 2 * current["due_now"] + bool(current["note"])) if mode == "weak" else 0,
            random.random(),
        )

    return sorted(candidates, key=priority)[:count]


def insert_item(db, sid, position, item):
    choices = list(enumerate(item["choices"]))
    random.shuffle(choices)
    snapshot = {
        **item,
        "choices": [choice for _, choice in choices],
        "answer": next(index for index, (original, _) in enumerate(choices) if original == item["answer"]),
        "bank_version": BANK["version"],
    }
    db.execute(
        """INSERT INTO items(session_id,position,question_id,family,skill,snapshot,status)
           VALUES (?,?,?,?,?,?,?)""",
        (sid, position, item["id"], item["family"], item["skill"], json.dumps(snapshot), "unseen"),
    )


def start(db, data):
    mode = data.get("mode")
    require(mode in ("practice", "weak", *ASSESSMENTS), "Choose a session type.")
    timer = data.get("timer", "none")
    require(timer in ("none", "up", "down"), "Choose a timer mode.")
    minutes = data.get("minutes", 20)
    require(type(minutes) is int and 1 <= minutes <= 180, "Enter a time from 1 to 180 minutes.")
    if mode == "checkpoint":
        require(db.execute("SELECT 1 FROM sessions WHERE mode='baseline' AND finished IS NOT NULL").fetchone(),
                "Finish the baseline before starting the checkpoint.")
    previous = None
    retake = data.get("retake") is True
    if mode in ASSESSMENTS:
        previous = db.execute(
            "SELECT * FROM sessions WHERE mode=? AND archived IS NULL", (mode,),
        ).fetchone()
        if previous and not retake:
            return previous["id"]
        require(not previous or previous["finished"] is not None, "Finish the active set before starting a retake.")
    skill = data.get("skill", "all")
    level = data.get("level", "all")
    require(skill in ("all", *SKILLS) and level in ("all", *LEVELS), "Choose a skill and difficulty.")
    count = 20 if mode in ASSESSMENTS else data.get("count", 5)
    require(count in (5, 10, 20), "Choose 5, 10, or 20 questions.")
    questions = choose_questions(db, mode, skill, level, count)
    if mode in ASSESSMENTS:
        require(questions, "No complete fresh assessment remains. Add a reviewed form before retaking.")
        if previous:
            archive_assessment(db, previous["id"])
    else:
        require(questions, "No fresh or due questions match those filters. Try another skill or level.")
    sid = uuid.uuid4().hex
    now = time.time()
    db.execute(
        """INSERT INTO sessions(id,mode,skill,level,timer,started,deadline,requested,target)
           VALUES (?,?,?,?,?,?,?,?,?)""",
        (sid, mode, skill, level, timer, now, now + minutes * 60 if timer == "down" else None, count, setting(db)),
    )
    for position, item in enumerate(questions):
        insert_item(db, sid, position, item)
    db.execute("UPDATE items SET status='seen' WHERE session_id=? AND position=0", (sid,))
    event(db, "session_started", sid, mode=mode, skill=skill, level=level, timer=timer, requested=count, available=len(questions), retake=retake)
    return sid


def update_review(db, item, correct, at):
    row = db.execute("SELECT card FROM reviews WHERE skill=?", (item["skill"],)).fetchone()
    card = Card.from_json(row["card"]) if row else Card()
    rating = Rating.Hard if correct and item["hinted"] else Rating.Good if correct else Rating.Again
    card, _ = SCHEDULER.review_card(card, rating, datetime.fromtimestamp(at, timezone.utc))
    db.execute(
        """INSERT INTO reviews VALUES (?,?,?) ON CONFLICT(skill)
           DO UPDATE SET card=excluded.card,due=excluded.due""",
        (item["skill"], card.to_json(), card.due.timestamp()),
    )
    event(db, "review_scheduled", item["session_id"], skill=item["skill"], rating=rating.name, due=card.due.timestamp())


def grade(db, item, choice, at):
    snapshot = json.loads(item["snapshot"])
    correct = int(choice == snapshot["answer"])
    db.execute(
        """UPDATE items SET status='answered',choice=?,correct=?,answered_at=?
           WHERE session_id=? AND position=?""",
        (choice, correct, at, item["session_id"], item["position"]),
    )
    event(db, "answer_graded", item["session_id"], question=item["question_id"], skill=item["skill"],
          status="correct" if correct else "incorrect", hinted=bool(item["hinted"]),
          misconception=snapshot["misconception"] if not correct else None)
    return correct


def finish(db, session, reason):
    if session["finished"] is not None:
        return
    sid = session["id"]
    now = time.time()
    if session["mode"] in ASSESSMENTS:
        for item in get_items(db, sid):
            if item["status"] == "draft":
                grade(db, item, item["choice"], now)
    db.execute("UPDATE sessions SET finished=?,reason=? WHERE id=?", (now, reason, sid))
    stats = summary(get_items(db, sid))
    event(db, "session_finished", sid, reason=reason, **{key: stats[key] for key in ("total", "correct", "answered", "unanswered", "skipped")})


def expire_sessions(db):
    sessions = db.execute("SELECT * FROM sessions WHERE finished IS NULL AND deadline <= ?", (time.time(),)).fetchall()
    for session in sessions:
        finish(db, session, "time_elapsed")


def add_followup(db, session, item):
    sid = session["id"]
    next_position = item["position"] + 1
    upcoming = [row for row in get_items(db, sid) if row["position"] >= next_position]
    if not upcoming or upcoming[0]["status"] != "unseen":
        return
    exposed = shown_families(db)
    if upcoming[0]["skill"] == item["skill"] and upcoming[0]["family"] not in exposed:
        return
    existing = [
        row for row in upcoming
        if row["skill"] == item["skill"] and row["status"] == "unseen" and row["family"] not in exposed
    ]
    if existing:
        first = upcoming[0]
        later = existing[0]
        # A temporary family keeps the uniqueness constraint active during the swap.
        db.execute("UPDATE items SET family=? WHERE session_id=? AND position=?", (uuid.uuid4().hex, sid, first["position"]))
        for destination, source in ((later, first), (first, later)):
            db.execute(
                "UPDATE items SET question_id=?,family=?,skill=?,snapshot=? WHERE session_id=? AND position=?",
                (source["question_id"], source["family"], source["skill"], source["snapshot"], sid, destination["position"]),
            )
        event(db, "followup_selected", sid, skill=item["skill"], question=later["question_id"])
        return
    in_session = {row["family"] for row in get_items(db, sid)}
    candidates = [
        question for question in QUESTIONS
        if question["pool"] == "practice" and question["skill"] == item["skill"]
        and question["family"] not in exposed | in_session
        and session["level"] in ("all", question["level"])
    ]
    if candidates:
        followup = random.choice(candidates)
        db.execute("DELETE FROM items WHERE session_id=? AND position=?", (sid, next_position))
        insert_item(db, sid, next_position, followup)
        event(db, "followup_selected", sid, skill=item["skill"], question=followup["id"])


def action(db, sid, data):
    session = get_session(db, sid)
    name = data.get("action")
    if session["finished"] is not None and name != "open":
        return
    if name == "finish":
        finish(db, session, "submitted")
        return
    if name == "open":
        position = data.get("position")
        require(type(position) is int, "Choose a question to open.")
        cursor = db.execute(
            """UPDATE items SET status=CASE WHEN status='unseen' THEN 'seen' ELSE status END
               WHERE session_id=? AND position=?""",
            (sid, position),
        )
        require(cursor.rowcount, "That question is outside the session.")
        db.execute("UPDATE sessions SET position=? WHERE id=?", (position, sid))
        event(db, "question_opened", sid, position=position)
        return
    position = data.get("position")
    require(type(position) is int and position == session["position"], "This question changed. Reload the session.")
    item = db.execute("SELECT * FROM items WHERE session_id=? AND position=?", (sid, position)).fetchone()
    assessment = session["mode"] in ASSESSMENTS
    if name == "hint":
        require(not assessment and item["status"] != "answered", "Hints are available before grading in practice.")
        if not item["hinted"]:
            db.execute("UPDATE items SET hinted=1 WHERE session_id=? AND position=?", (sid, position))
            event(db, "hint_opened", sid, question=item["question_id"])
    elif name == "skip":
        if item["status"] != "answered":
            db.execute("UPDATE items SET status='skipped',choice=NULL WHERE session_id=? AND position=?", (sid, position))
            event(db, "question_skipped", sid, question=item["question_id"])
    elif name in ("select", "answer"):
        choice = data.get("choice")
        require(type(choice) is int and 0 <= choice < 4, "Choose an answer first.")
        if item["status"] == "answered":
            return
        if assessment or name == "select":
            if item["status"] != "draft" or item["choice"] != choice:
                db.execute("UPDATE items SET status='draft',choice=? WHERE session_id=? AND position=?", (choice, sid, position))
                event(db, "answer_saved", sid, question=item["question_id"])
        else:
            at = time.time()
            correct = grade(db, item, choice, at)
            update_review(db, item, correct, at)
            if not correct:
                add_followup(db, session, item)
    else:
        require(False, "Unknown session action.")


def summary(items):
    answered = sum(item["status"] == "answered" for item in items)
    correct = sum(item["correct"] == 1 for item in items)
    hinted = sum(item["hinted"] and item["status"] == "answered" for item in items)
    skipped = sum(item["status"] == "skipped" for item in items)
    return {
        "total": len(items),
        "answered": answered,
        "correct": correct,
        "hinted": hinted,
        "skipped": skipped,
        "unanswered": len(items) - answered,
    }


def session_view(db, sid):
    session = get_session(db, sid)
    items = get_items(db, sid)
    assessment = session["mode"] in ASSESSMENTS
    position = session["position"]
    now = time.time()
    navigation = []
    for item in items:
        status = item["status"]
        if status == "answered":
            status = "correct" if item["correct"] else "incorrect"
        navigation.append(status)
    item = items[position]
    snapshot = json.loads(item["snapshot"])
    visible = bool(session["finished"] or (not assessment and item["status"] == "answered"))
    question = {
        key: snapshot[key]
        for key in ("prompt", "choices", "level", "skill")
    }
    question.update(
        status=item["status"], choice=item["choice"], hinted=bool(item["hinted"]),
        hint=snapshot["hint"] if item["hinted"] else None,
        feedback={
            "answer": snapshot["answer"],
            "explanation": snapshot["explanation"],
            "correct": bool(item["correct"]),
        } if visible else None,
    )
    return {
        **dict(session),
        "now": now,
        "summary": summary(items),
        "navigation": navigation,
        "question": question,
    }


def archive_assessment(db, sid):
    row = get_session(db, sid)
    require(row["mode"] in ASSESSMENTS and row["finished"] is not None, "Only completed assessments can be archived.")
    if row["archived"] is None:
        db.execute("UPDATE sessions SET archived=? WHERE id=?", (time.time(), sid))
        event(db, "assessment_archived", sid, mode=row["mode"])


def assessment_result(db, row):
    items = get_items(db, row["id"])
    return {
        "id": row["id"], "mode": row["mode"], "finished": row["finished"], "target": row["target"], **summary(items),
        "skills": {skill: summary([item for item in items if item["skill"] == skill]) for skill in SKILLS},
    }


def overview(db):
    assessments = db.execute(
        """SELECT * FROM sessions WHERE mode IN ('baseline','checkpoint') AND finished IS NOT NULL
           ORDER BY finished DESC"""
    ).fetchall()
    assessment_results = {row["mode"]: assessment_result(db, row) for row in assessments if row["archived"] is None}
    archived = [assessment_result(db, row) for row in assessments if row["archived"] is not None]
    active = [dict(row) for row in db.execute("SELECT * FROM sessions WHERE finished IS NULL ORDER BY started DESC")]
    recent_practice = [
        {"id": row["id"], "mode": row["mode"], "finished": row["finished"], **summary(get_items(db, row["id"]))}
        for row in db.execute(
            """SELECT id,mode,finished FROM sessions WHERE mode IN ('practice','weak') AND finished IS NOT NULL
               ORDER BY finished DESC LIMIT 5"""
        )
    ]
    return {
        "target": setting(db),
        "skills": skill_progress(db),
        "active": active,
        "results": assessment_results,
        "fresh_assessments": {mode: bool(fresh_assessment_questions(db, mode)) for mode in ASSESSMENTS},
        "archived_assessments": archived,
        "recent_practice": recent_practice,
    }


def set_target(db, target):
    require(type(target) is int and 1 <= target <= 100, "Enter a target from 1 to 100 percent.")
    db.execute("UPDATE settings SET target=? WHERE id=1", (target,))
    event(db, "target_changed", target=target)


def save_note(db, data):
    skill = data.get("skill")
    body = data.get("body")
    require(skill in SKILLS and isinstance(body, str) and len(body) <= 2000, "Enter a note of up to 2,000 characters.")
    body = body.strip()
    if body:
        db.execute(
            "INSERT INTO notes VALUES (?,?,?) ON CONFLICT(skill) DO UPDATE SET body=excluded.body,updated=excluded.updated",
            (skill, body, time.time()),
        )
    else:
        db.execute("DELETE FROM notes WHERE skill=?", (skill,))
    event(db, "note_saved" if body else "note_removed", skill=skill)


def health(db):
    check = db.execute("PRAGMA quick_check").fetchone()[0]
    foreign_key_errors = len(db.execute("PRAGMA foreign_key_check").fetchall())
    return {
        "ok": check == "ok" and foreign_key_errors == 0,
        "database": check,
        "foreign_key_errors": foreign_key_errors,
        "schema_version": db.execute("PRAGMA user_version").fetchone()[0],
        "bank_version": BANK["version"],
        "question_count": len(QUESTIONS),
        "event_count": db.execute("SELECT COUNT(*) FROM events").fetchone()[0],
    }
