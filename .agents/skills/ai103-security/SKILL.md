---
name: ai103-security
description: Review defensive security, privacy, and local diagnostics for the AI-103 practice app or course demo changes.
---

Keep practice listening on loopback. Preserve Host and Origin validation, strict local routes, request size limits, safe text rendering, and answer-key controls. Review for authorization boundaries if the app is ever proposed for shared use.

- Keep note bodies, credentials, and learner responses out of the rotating request log. Record diagnostic request IDs, status, and latency there. Keep durable study events in SQLite and use local synthetic data for checks.
- Never stage learner databases, logs, local environment settings, tokens, or private course source files. Check the selected paths before commit and inspect release contents.
- In Azure demos use the owning infrastructure guidance and Azure CLI credentials where already established. Validate with fixtures or dry runs when suitable. Do not copy intentionally vulnerable demo patterns into the practice app.

Use [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/) for defensive verification criteria.
