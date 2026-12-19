---
name: ai103-development
description: Design or implement changes to AI-103 code, storage, architecture, tests, or developer documentation.
---

Read the root AGENTS.md and inspect the owning entry point. The practice app and individual Azure lessons have separate environments. Keep browser behavior in `practice/web/`, session policy and transactional persistence in `practice/study.py`, and transport in `practice/app.py`.

- Preserve existing client behavior unless the change explicitly revises it. Store durable state with constraints or a migration. Test an old database if the schema changes and test an interrupted or repeated action when it affects persisted outcomes.
- Prefer a readable implementation and one authoritative calculation for grades, choices, and time. Keep learning content in source files rather than hard-coding copy into the transport.
- Validate practice changes with `rtk proxy uv run --locked --project practice python -m unittest discover -s practice -v` and the documented entry point. Check browser behavior for changes to focus, controls, or presentation.
- Update the closest owning README when behavior or setup changes. Put learner instructions, troubleshooting, and developer explanations in the appropriate existing sections. Keep dependency commands locked and repeatable.

Use [Diátaxis](https://diataxis.fr/) to keep tutorials, tasks, reference, and explanation distinct. Use [Azure Well-Architected](https://learn.microsoft.com/en-us/azure/well-architected/) when evaluating a real Azure workload.
