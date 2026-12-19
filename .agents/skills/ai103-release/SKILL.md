---
name: ai103-release
description: Verify AI-103 changes for local release, commit checkpoints, publish an authorized Git tag, or prepare a deployment.
---

Check status, branch, target remote, and existing tags. Stage task-owned paths. Commit coherent checkpoints after verification. Push the authorized feature branch and an annotated, unique tag, then verify the remote ref targets the tested commit. Report hashes, test results, and any integration limits.

- For a local practice release run the locked installation, SQLite health check, unit tests, and a browser smoke test when UX changed. Exercise migration before release when changing schema. Keep runtime data outside the commit.
- The practice app is shipped as a local project. A Git push or tag does not deploy it. If cloud deployment is separately authorized, read the owning `infra/README.md` and CI configuration, identify intended resources, and verify the authorized environment with the least-impact check.
- Record what was actually deployed or verified. Retain the lockfile and use a reversible change to roll back code. Back up the local study directory before manual data recovery or migration troubleshooting.

Use the [Azure Well-Architected operational excellence guidance](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/) for live deployments.
