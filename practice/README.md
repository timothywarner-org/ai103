# AI-103 Practice

Practice all 18 AI-103 lessons across five exam domains. See the [question bank and lesson index](content/README.md) to find a lesson's scenarios or update a scored form.

Run from this directory.

```sh
uv sync --locked
uv run --locked python app.py
```

Open [AI-103 Practice](http://127.0.0.1:8765/). The app binds to loopback and the practice sessions use local data. The first install needs package access. The lesson demos linked from the app can still require Azure.

## Study flow

1. Take the 20-question baseline before studying to get a starting score.
2. Practice in sets of 5, 10, or 20. Pick a domain or lesson and level, or open **Weak areas** to prioritize recent misses, hints, notes, and scheduled reviews. Narrow filters can yield shorter sets. Already viewed practice questions return when review is due.
3. Check an answer to see an explanation and a link to the lesson. A missed practice question can move a fresh question on the same skill into the next slot if the untouched queue and filters allow it.
4. Take the separate 20-question checkpoint after practice, ideally in a later session. It uses an independent fixed question pool. Each assessment shows its current result and keeps archived results available for review. An unanswered or skipped item earns zero there. The default 85% target is editable, and each scored set records its starting target.
5. Review **Progress** for results by exam domain and expand **Scores by lesson** for item counts. The percentage describes this course's practice assessments. Microsoft reports its certification exam on a scaled score.

Press **1–4** to select, **Enter** to check or continue, **←/→** to move, **H** for a hint, **S** to skip, **M** for a skill note, or **?** to list shortcuts. The answer and navigation controls stay pinned to the bottom. **Compact** reduces spacing and hides the lesson link. Switching sections preserves the session, and **Resume** returns to the same question.

Untimed is the default. Count-up tracks time since starting. Countdown continues if the tab closes and submits saved assessment answers when the app next processes the expiry. In practice, use **Check answer** to grade a selection. Selection is saved as a draft until graded. Hints and notes are disabled while answering a scored set. Notes help prioritize a skill in the weak-area queue.

## Retakes and archived results

In **Checkpoints**, select a completed assessment and choose **Start fresh retake**. This archives its prior result and uses a form with no question families assigned to any earlier assessment in that local data file. Two fresh course forms are shared across baseline and checkpoint retakes. Once both are used, the app reports that there is no complete fresh form. Follow the [content guide](content/README.md) to add another reviewed form.

Use **Progress → Archive result** to move a completed assessment out of the current results. Find its score and answers under **Archived assessments**. Archiving leaves the practice history, review schedule, and notes available. Completed retrieval pilot assessments appear in history with a Pilot label. Unfinished pilot sessions remain resumable.

## Question bank and tracking

The current course bank contains 134 original scenarios. It has 54 lesson practice items and 80 independent assessment items. The app also retains the 84-item retrieval pilot bank. Each session keeps a snapshot of the question text, shuffled choices, and answer key. See the [content guide](content/README.md) for the layout and schema.

The SQLite store records settings, session options, start and finish times, position, question status, submitted choice, correctness, hints, notes, FSRS schedule, and timestamped events. The session states distinguish unseen, viewed, skipped, saved, and graded. A skipped item can be revisited before submitting.

## Diagnostics and logs

- **Diagnostics** in the session lobby checks database integrity and shows the bank and event counts. The same check is available at `/api/health` or with `uv run --locked python app.py --check`.
- `.data/practice.log` contains rotating JSON lines for startup, shutdown, HTTP status and latency, request references, and exceptions. An error reference in the UI matches the request ID in this log.
- `.data/practice.sqlite3` contains the durable study event history. Events include starts, navigation, skips, saved answers, hints, grades, follow-up selection, scheduled reviews, target changes, and submission, and assessment archives. The event log records note changes without storing note text in event details.

```sh
sqlite3 -header -column .data/practice.sqlite3 \
  "SELECT id, datetime(at,'unixepoch') AS utc, event, details FROM events ORDER BY id DESC LIMIT 15"
```

Set `AI103_PRACTICE_DATA` to use a different data directory, for example for a clean test run. To back up your local study data, stop the server and copy that directory. The default data directory is ignored by Git.
