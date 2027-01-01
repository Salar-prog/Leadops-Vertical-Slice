# LeadOps Vertical Slice — Agent-Agnostic Build Prompt

Read `LEADOPS_VERTICAL_SLICE_SPEC.md` completely before making changes.

Read `LEADOPS_SPEC.md` completely if it exists. The full specification is the parent architecture; the vertical-slice specification is the authoritative scope reduction. Preserve the parent's architecture, but do not implement excluded full-product features.

## Inspect first

1. Inspect repository tree, Git branch/status, uncommitted changes and existing implementation.
2. Read `docs/implementation-status.md` if present.
3. Inspect Docker, Python, Node, frontend/backend, database and test setup.
4. Determine whether Docker/Compose, shell, network, target host and external credentials are available.
5. Do not assume the coding environment is the target i3-2100 Ubuntu machine.
6. Preserve useful work. Do not delete or overwrite data.
7. Run existing tests and record the baseline before changing code.

## Build the actual vertical slice

Required end-to-end path:

Campaign created
→ real OpenStreetMap Overpass discovery
→ businesses persisted in LeadOps SQLite
→ HTTP website enrichment
→ optional Obscura JavaScript fallback
→ deterministic qualification
→ template email draft
→ operator approval
→ controlled test email
→ actual status/log visibility
→ same records in conventional CRM and 3D CRM.

The main interface is one LAN website. n8n is an internal visual workflow engine, not the main UI. All visible controls must work. No mock metrics, fake health, fabricated production records, inert buttons or simulated workflows.

## Preserve architecture and scope

Use Docker Compose, FastAPI serving React/TypeScript/Vite directly, SQLAlchemy/Alembic, SQLite, one n8n workflow, Python worker with SQLite job queue, HTTPX/selectolax, Obscura CDP fallback, React Three Fiber and SMTP.

Do not add a reverse proxy, outbound proxy, tunnel, Redis, PostgreSQL, Celery, Kafka, Kubernetes, Chromium by default, local LLM, AI drafting, IMAP/reply tracking, follow-up automation, multiple source providers, multiple n8n workflows, multi-user/multi-tenant functionality, shell execution or Docker socket access.

Use Overpass as the one actual discovery source. Respect its policy, rate limits, attribution and ODbL. Do not scrape the OSM website or add Google Places in this slice.

## Engineering requirements

- Pin versions; no floating `latest`.
- Verify version-specific details against current official docs.
- n8n public API `/api/v1` and authenticated production webhooks only; never `/rest/*`.
- Obscura CDP must be authenticated and internal-only. No stealth or proxy. Do not silently install Chromium if it fails.
- Implement SSRF protection, DNS/redirect rechecks and private/link-local IP blocking.
- Browser concurrency one.
- SQLite WAL, busy timeout, short transactions, atomic job claims, leases, retries and cooperative cancellation.
- Email disabled by default. Test mode only to operator address. External sending requires explicit safe-send enablement, approval and separate confirmation.
- No real external emails in tests.
- No secrets in frontend or logs.
- No Docker socket.
- Ask before host firewall/OS changes, destructive data changes or real external email.
- Keep project state and progress in repository files.

## Work in phases

Follow VS1–VS8 in the specification:
1. Baseline/infrastructure.
2. Authentication/database.
3. Control plane/one n8n workflow.
4. Discovery/queue/worker.
5. Enrichment/Obscura/qualification.
6. CRM/3D.
7. Draft/approval/safe email.
8. Hardening/evaluation.

At each phase:
- Run relevant tests.
- Record every check as PASS, FAIL or NOT RUN.
- Fix FAIL before continuing unless the spec defines a fallback.
- Update `docs/implementation-status.md` with completed work, exact commands/results, blockers, deviations and next phase.
- Report a concise milestone summary.
- Continue unless blocked or a decision is needed.

Do not stop at scaffolding or Compose. Implement the complete vertical slice.

## Tests and truthfulness

Use local website fixtures and fake SMTP. Run Python/frontend lint, type checks, tests and production build; Alembic checks; API integration tests; n8n workflow import/webhook tests; job idempotency/lease/cancellation tests; SSRF tests; Obscura compatibility/resource benchmark; Compose smoke test; backup/restore; LAN test from a second device where available.

Do not claim an unrun test passed. If target host, Docker, network, provider credentials or second LAN device is unavailable, mark the check NOT RUN, explain why and give exact commands/actions to complete it.

## Evaluate the stack

Create `docs/vertical-slice-evaluation.md`. Record measured RAM/CPU, startup time, scraping throughput, browser memory, 3D browser performance, disk use, deployment steps and troubleshooting burden.

Evaluate n8n, FastAPI, SQLite, SQLite queue, HTTPX/selectolax, Obscura, React/TypeScript, React Three Fiber and Docker Compose. Recommend KEEP, KEEP WITH CHANGES or REPLACE for each, backed by observed evidence. Identify clean extensions and areas requiring redesign in the full project.

## Final report

Report what works end-to-end, completed phases, PASS/FAIL/NOT RUN results, deployment status, actual resource measurements, Obscura compatibility, n8n integration, 3D CRM performance, backup/restore, technology recommendations, limitations and exact run instructions.

Do not claim production readiness. The objective is an evidence-based decision about the full LeadOps architecture.

Start by inspecting the repository and reporting the baseline. Then begin VS1.
