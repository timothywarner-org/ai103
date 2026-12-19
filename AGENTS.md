# AI-103 project guidance

Build a course companion that helps learners explain an Azure decision, try it in the right environment, and apply it to a fresh problem. Keep local practice fast and self-contained. Treat exam readiness as an evidence question. Score independent answers, show the coverage behind a score, and route misses to a specific lesson and a different scenario.

## Architecture and design

- `lessons/` contains the canonical 18-lesson path. `lessons-source-2/` maps optional companion episodes. The course objectives and recorded lesson titles govern the public course structure. See [Claude's course notes](CLAUDE.md) for original authoring context.
- `practice/` is a separate loopback app. `app.py` handles HTTP, `study.py` owns grading and state, `content/` owns the reviewed course bank and `bank.json` preserves the original pilot content, and `web/` owns presentation. Use SQLite transactions and database constraints for state transitions. Leave per-lesson environments independent.
- Choose the smallest implementation that meets the learner's need. Make state transitions explicit, use stable identifiers, and preserve old attempt snapshots during migrations. Add dependencies only when their benefit offsets installation and maintenance.
- Keep primary actions in predictable locations across selection, hint, feedback, and review. Provide visible focus and keyboard navigation, disable shortcuts while entering text, and communicate statuses with text as well as color.
- Keep notes, history, and logs local. Treat real Azure access, deployment, and release publication as separate authorized actions. Use fake or recorded fixtures for local exercises that do not require live services.

## Project skills

| Task | Skill |
| --- | --- |
| Architecture, code, schema, and developer documentation | [ai103-development](.agents/skills/ai103-development/SKILL.md) |
| Lesson content and question authoring | [ai103-course-authoring](.agents/skills/ai103-course-authoring/SKILL.md) |
| Scoring, retakes, archives, and spaced review | [ai103-assessment](.agents/skills/ai103-assessment/SKILL.md) |
| Learner UI, accessibility, and browser verification | [ai103-learning-ux](.agents/skills/ai103-learning-ux/SKILL.md) |
| Local security and diagnostics | [ai103-security](.agents/skills/ai103-security/SKILL.md) |
| Git checkpoints, tags, and deployment verification | [ai103-release](.agents/skills/ai103-release/SKILL.md) |

Follow the relevant skill before changing the corresponding surface. Prefix shell commands with `rtk`. Verify through the normal entry point and report what ran. Commit small coherent checkpoints when asked to check in this work, and publish only to the authorized remote and branch.

Project instructions and skills follow the conventions documented by [OpenAI Codex](https://learn.chatgpt.com/docs/agent-configuration/agents-md), [OpenAI skill workflows](https://developers.openai.com/blog/skills-agents-sdk), and [Claude Code skills](https://code.claude.com/docs/en/skills).
