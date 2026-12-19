import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import study


class PracticeTests(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(study, "DATA", Path(directory)))
        self.enterContext(patch.object(study, "DATABASE", Path(directory) / "study.sqlite3"))
        study.initialize()

    def test_practice_draft_resume_skip_hint_and_regrade(self):
        with study.transaction() as db:
            sid = study.start(db, {"mode": "practice", "skill": "strategy", "count": 5})
            item = study.get_items(db, sid)[0]
            correct = json.loads(item["snapshot"])["answer"]
            study.action(db, sid, {"action": "hint", "position": 0})
            study.action(db, sid, {"action": "select", "position": 0, "choice": correct})
        with study.transaction() as db:
            view = study.session_view(db, sid)
            self.assertIsNone(view["question"]["feedback"])
            self.assertEqual(view["question"]["choice"], correct)
            self.assertTrue(view["question"]["hinted"])
            study.action(db, sid, {"action": "skip", "position": 0})
            self.assertEqual(study.session_view(db, sid)["navigation"][0], "skipped")
            study.action(db, sid, {"action": "answer", "position": 0, "choice": correct})
            study.action(db, sid, {"action": "answer", "position": 0, "choice": (correct + 1) % 4})
            view = study.session_view(db, sid)
            self.assertEqual(view["summary"]["correct"], 1)
            self.assertEqual(view["summary"]["hinted"], 1)
            self.assertIsNotNone(study.skill_progress(db)["strategy"]["due"])
            self.assertEqual(db.execute("SELECT COUNT(*) FROM events WHERE event='answer_graded'").fetchone()[0], 1)

    def test_assessment_privacy_scoring_and_distinct_forms(self):
        with study.transaction() as db:
            study.set_target(db, 89)
            with self.assertRaises(study.UserError):
                study.start(db, {"mode": "checkpoint"})
            sid = study.start(db, {"mode": "baseline"})
            all_rows = study.get_items(db, sid)
            correct = json.loads(all_rows[0]["snapshot"])["answer"]
            with self.assertRaises(study.UserError):
                study.action(db, sid, {"action": "hint", "position": 0})
            study.action(db, sid, {"action": "answer", "position": 0, "choice": correct})
            self.assertIsNone(study.session_view(db, sid)["question"]["feedback"])
            study.action(db, sid, {"action": "open", "position": 1})
            study.action(db, sid, {"action": "skip", "position": 1})
            study.action(db, sid, {"action": "finish"})
            study.action(db, sid, {"action": "open", "position": 0})
            view = study.session_view(db, sid)
            self.assertEqual(view["target"], 89)
            self.assertEqual(view["summary"], {
                "total": 20, "answered": 1, "correct": 1, "hinted": 0, "skipped": 1, "unanswered": 19,
            })
            self.assertTrue(view["question"]["feedback"]["correct"])
            self.assertEqual(study.start(db, {"mode": "baseline"}), sid)
            other = study.start(db, {"mode": "checkpoint"})
            practice = study.start(db, {"mode": "practice", "count": 20})
            families = [{row["family"] for row in study.get_items(db, key)} for key in (sid, other, practice)]
            self.assertEqual(len(set.union(*families)), sum(map(len, families)))

    def test_miss_moves_fresh_same_skill_forward(self):
        with study.transaction() as db:
            first = next(question for question in study.QUESTIONS if question["skill"] == "strategy" and question["pool"] == "practice")
            second = next(question for question in study.QUESTIONS if question["skill"] == "grounding" and question["pool"] == "practice")
            later = next(question for question in study.QUESTIONS if question["skill"] == "strategy" and question["pool"] == "practice" and question is not first)
            with patch.object(study, "choose_questions", return_value=[first, second, later]):
                sid = study.start(db, {"mode": "practice"})
            rows = study.get_items(db, sid)
            wrong = (1 + json.loads(rows[0]["snapshot"])["answer"]) % 4
            study.action(db, sid, {"action": "answer", "position": 0, "choice": wrong})
            rows = study.get_items(db, sid)
            self.assertEqual([row["question_id"] for row in rows], [first["id"], later["id"], second["id"]])
            self.assertEqual(study.skill_progress(db)["strategy"]["gap"], 1)
            study.save_note(db, {"skill": "strategy", "body": "Review hybrid search."})
            self.assertEqual(study.skill_progress(db)["strategy"]["note"], "Review hybrid search.")
            self.assertNotIn("Review hybrid search.", str(db.execute("SELECT details FROM events WHERE event='note_saved'").fetchone()[0]))

    def test_retake_archives_previous_and_exhausted_bank_preserves_latest(self):
        with study.transaction() as db:
            ids = []
            families = set()
            for index in range(3):
                sid = study.start(db, {"mode": "baseline", "retake": index > 0})
                items = study.get_items(db, sid)
                assigned = {row["family"] for row in items}
                self.assertEqual(len(assigned), 20)
                self.assertFalse(families & assigned)
                self.assertEqual(len({study.SKILLS[row["skill"]]["lesson"] for row in items}), 18)
                families.update(assigned)
                ids.append(sid)
                study.action(db, sid, {"action": "finish"})
            with self.assertRaises(study.UserError):
                study.start(db, {"mode": "baseline", "retake": True})
            overview = study.overview(db)
            result = overview["results"]["baseline"]
            self.assertEqual(result["id"], ids[-1])
            self.assertEqual({key: value["total"] for key, value in result["domains"].items()},
                             {"plan": 5, "generative": 7, "vision": 3, "text": 3, "extraction": 2})
            self.assertEqual({entry["id"] for entry in overview["archived_assessments"]}, set(ids[:-1]))
            self.assertFalse(overview["fresh_assessments"]["baseline"])
            checkpoint = study.start(db, {"mode": "checkpoint"})
            self.assertFalse(families & {row["family"] for row in study.get_items(db, checkpoint)})

    def test_targeted_lesson_and_domain_filters(self):
        with study.transaction() as db:
            sid = study.start(db, {"mode": "practice", "skill": "lesson:16", "level": "applied"})
            item, = study.get_items(db, sid)
            correct = json.loads(item["snapshot"])["answer"]
            study.action(db, sid, {"action": "answer", "position": 0, "choice": (correct + 1) % 4})
            targeted = study.start(db, {"mode": "weak", "skill": "domain:text", "count": 5})
            rows = study.get_items(db, targeted)
            self.assertTrue(all(study.SKILLS[row["skill"]]["domain"] == "text" for row in rows))
            self.assertEqual(rows[0]["skill"], "lesson-16")
            self.assertNotEqual(rows[0]["family"], item["family"])

    def test_v2_assessment_is_preserved_but_not_counted_as_course_baseline(self):
        with study.transaction() as db:
            sid = study.start(db, {"mode": "baseline"})
            study.action(db, sid, {"action": "finish"})
            db.execute("DROP INDEX active_assessment_by_series")
            db.execute("ALTER TABLE sessions DROP COLUMN series")
            db.execute("PRAGMA user_version=2")
        study.initialize()
        with study.transaction() as db:
            self.assertEqual(study.get_session(db, sid)["series"], "pilot")
            self.assertEqual(study.overview(db)["archived_assessments"][0]["id"], sid)
            self.assertEqual(study.get_items(db, sid)[0]["status"], "seen")
            self.assertNotIn("baseline", study.overview(db)["results"])
            with self.assertRaises(study.UserError):
                study.start(db, {"mode": "checkpoint"})
            self.assertNotEqual(study.start(db, {"mode": "baseline"}), sid)

    def test_expiry_scores_saved_assessment_choices_once(self):
        with study.transaction() as db:
            sid = study.start(db, {"mode": "baseline", "timer": "down", "minutes": 1})
            item = study.get_items(db, sid)[0]
            correct = json.loads(item["snapshot"])["answer"]
            study.action(db, sid, {"action": "select", "position": 0, "choice": correct})
            db.execute("UPDATE sessions SET deadline=0 WHERE id=?", (sid,))
            study.expire_sessions(db)
            study.expire_sessions(db)
            view = study.session_view(db, sid)
            self.assertEqual(view["reason"], "time_elapsed")
            self.assertEqual(view["summary"]["correct"], 1)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM events WHERE event='session_finished'").fetchone()[0], 1)
            self.assertTrue(study.health(db)["ok"])


if __name__ == "__main__":
    unittest.main()
