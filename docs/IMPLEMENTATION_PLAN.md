# FieldOps AI — Milestone 0 and 1 plan

## Audit result

The local repository had no tracked or untracked application files, no
manifests, no frontend/backend, no tests, and no configured Git remote. Git is
initialized on branch `main` with no commits. Python 3.14.2 is available;
Node/npm, uv, Ruff, and pytest were not available on PATH. The GitHub repository
`mvfernando/fieldops-ai` exists and is public, but currently contains only its
one-line README.

No existing conventions or implementation work were found to preserve.

## M0 — audit and setup

### Delivered in this pass

- `AGENTS.md` with the project's safety, scope, provider, testing, and
  milestone rules plus the audit baseline.
- `README.md` describing the project, current status, provider boundary, and
  safety limits.
- `.env.example` matching the specification without secrets.
- `docs/AUTHENTICATION.md` documenting the current absence of application auth
  and the planned backend-only credential flow.
- This plan with explicit open decisions and acceptance criteria.

### Remaining M0 actions after confirmation

1. Decide whether the local checkout should be connected to
   `https://github.com/mvfernando/fieldops-ai.git` and which branch/commit
   policy to use.
2. Confirm the supported Python version and dependency/bootstrap tool. Python
   3.14.2 is installed, but the specification asks for Python 3.12 or a stable
   supported version and the current environment has no `uv`.
3. Confirm whether to install Python tooling and whether a Node runtime is
   allowed/required for the frontend milestone.
4. After those decisions, add the minimal reproducible project scaffolding and
   setup instructions. This is still M0 setup, not product implementation.

### M0 acceptance

- Repository conventions, available tools, and Git/GitHub state are recorded.
- Setup and scope are documented without claiming an application exists.
- No existing work is deleted or replaced.
- No secrets, client data, NVIDIA identifiers, or invented endpoints are added.

## M1 — backend and deterministic mock — complete

The approved decisions were applied: work remains on `main`, Python 3.12 is the
project target, uv manages an isolated environment, and the MVP has no user
authentication.

### Proposed deliverables

- Minimal FastAPI application with `GET /api/health`.
- Pydantic v2 models for context, provenance, certainty, priority, safety
  flags, and the complete analysis envelope.
- A provider protocol equivalent to `VisionLanguageProvider`.
- Deterministic `MockVisionLanguageProvider` that produces schema-valid output
  from synthetic inputs and clearly identifies `mock` mode.
- Backend validation for JPEG, PNG, and WEBP: MIME check, size limit, and
  signature/decoding check where practical; safe generated file identifiers.
- `POST /api/analyse` returning a temporary validated analysis only; no
  confirmed-record persistence.
- Consistent recoverable errors with no prompt, image, or credential leakage.
- Tests for valid/invalid image input, size limits, empty descriptions, mock
  schema validity, malformed provider output, provenance, and provider errors.
- Ruff configuration and a reproducible test command once tooling is installed.

Implemented in `backend/`; the current suite has 9 passing tests. The
foundation does not persist confirmed observations.

### Deliberate M1 exclusions

No database persistence, migrations, public image serving,
frontend, accounts, RBAC, autonomous actions, repair instructions, or real
client images. Those belong to later milestones or are out of scope.

## M2 — NVIDIA multimodal provider — complete

Implemented in `backend/app/providers/nvidia.py`:

- OpenAI-compatible `POST /v1/chat/completions` request.
- Inline base64 image input plus description and context.
- Approved model: `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning`.
- JSON response request, visible reasoning disabled, and strict Pydantic
  validation.
- Safe timeout and provider error handling without raw response or credential
  leakage.
- HTTP-mocked tests covering multimodal payloads, model selection, validation,
  and error redaction.

Live smoke test completed successfully with a synthetic boiler image and the
configured `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning` model. The response
was HTTP 200 and passed the server-side schema after normalizing the model's
`priorityAssessment` variant. The key remains local and is not committed.

## M3 — persistence and confirmed history — complete

- SQLAlchemy observation model and SQLite configuration.
- Alembic migration `0001_create_observations`.
- Explicit confirmation endpoint that stores original and human-edited
  analyses separately.
- Paginated history, detail, and deletion endpoints.
- Private image storage abstraction with generated names and safe deletion.
- Integration test covering confirmation, provenance preservation, history,
  detail, and deletion.

The M3 suite has 10 passing tests. NVIDIA live verification remains independent
of this milestone and is not required for mock-based persistence testing.

## M4 — browser review workflow — in progress

Implemented as a lightweight FastAPI-served interface because the environment
has no Node/npm runtime and the MVP does not need a second runtime yet.

- Responsive capture form with JPEG/PNG/WEBP upload and synthetic-data notice.
- Provider indicator, loading/error states, image preview, and privacy/safety
  copy.
- Editable summary, provenance sections, unknowns, priority rationale, follow-up
  questions, safety note, discard, and explicit confirmation.
- Confirmed-observation history with refresh and deletion.
- No automatic save after analysis.

The server serves `/` and the API remains under `/api`. Manual browser QA is
still recommended for keyboard navigation, mobile layout, and the full
NVIDIA-backed confirm flow.

### M1 acceptance

- The app starts without NVIDIA credentials.
- The health endpoint exposes only non-secret status and active provider mode.
- Mock analysis is deterministic and validates against the server-side schema.
- Invalid uploads and descriptions are rejected clearly.
- Analysis is never automatically saved as a confirmed observation.
- Tests and lint pass, or unavailable tooling/failures are explicitly reported.

## Decisions requiring confirmation

1. **GitHub synchronization:** approved to work directly on `main`; remote
   publishing is still a separate delivery action if desired.
2. **Python toolchain:** resolved to Python 3.12 with uv-managed local tooling.
3. **Frontend runtime:** approve Next.js + TypeScript for M4, or prefer a
   backend-served UI to avoid a second runtime?
4. **Authentication scope:** resolved to no user accounts, sessions, JWTs,
   OAuth, or RBAC in the MVP.
5. **Temporary analysis lifecycle:** before M3, should temporary images/results
   be held only in request memory, or may a private short-lived store be used?
6. **NVIDIA live smoke test:** configure a new local key, confirm quotas/terms,
   and run the provider against synthetic data only. The endpoint and model are
   now selected.

## Risks and mitigations

- Empty baseline can invite premature scaffolding: keep milestone gates and
  confirm decisions before M1.
- Python 3.14/tool availability may affect dependency support: pin a supported
  version and verify installation before coding.
- NVIDIA model capabilities are easy to assume incorrectly: verify official
  docs and account availability before M2.
- Mock output could be mistaken for real inference: show provider mode in
  development and metadata.
- Safety language could drift into diagnosis: schema, prompt, UI copy, and
  tests must enforce observation/provenance/unknowns and prohibit repairs.
- Secrets or sensitive images could leak: backend-only keys, private storage,
  generated names, redacted logs, synthetic data, and retention policy.
