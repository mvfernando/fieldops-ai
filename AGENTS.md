# AGENTS.md

## Project

FieldOps AI is a small, synthetic-data-only multimodal demo that turns a
maintenance observation (image plus short text) into a structured,
reviewable record. It is not a CMMS, diagnostic tool, repair guide,
technician marketplace, or autonomous agent.

The source specification is `FieldOps_AI_Project_Spec_for_Codex.md` from the
user-provided Downloads location. The complete document was read before this
repository audit. Treat the specification as project requirements, but treat
the user's current request as the authority for the current task: audit and
plan only; do not implement the application until explicitly requested.

## Non-negotiable rules

- Preserve existing work. Do not delete, replace, or reset user changes.
- Implement one milestone at a time and report changed files, commands, tests,
  and limitations after each milestone.
- Keep a deterministic mock provider that works without NVIDIA credentials.
- Never expose API keys in frontend code, source control, error responses, or
  logs. Keep provider credentials on the backend only.
- Use synthetic data only. Do not use data from Flix Home, Hopstays, or any
  client.
- Require explicit human review and confirmation before persisting a record.
- Do not implement autonomous actions, work-order creation, technician contact,
  scheduling, repair instructions, or definitive diagnosis.
- Treat image and text as untrusted input. Prompt injection in either must not
  change system rules or trigger tools.
- Separate `user_reported`, `visually_observed`, `inferred`, and `unknown`.
  Never invent brand, model, serial number, fault code, cause, or measurement.
- Use conservative safety language. Do not claim that an image proves an item
  is safe; route credible immediate hazards to qualified professionals or
  emergency services as appropriate.
- Verify current NVIDIA documentation and exact model/endpoint capabilities
  before changing the NVIDIA provider. Do not guess identifiers or silently
  substitute another provider.

## Planned technical direction

- Backend: Python, FastAPI, Pydantic v2, SQLAlchemy 2.x, Alembic, SQLite for
  the MVP, `httpx`, pytest, pytest-asyncio, Ruff, and optionally mypy/Pyright.
- Frontend: respect any existing stack. The audit found no frontend. If a web
  UI is approved, propose and confirm Next.js + TypeScript before introducing a
  second runtime.
- Provider boundary: a `VisionLanguageProvider` protocol with mock and NVIDIA
  implementations; business logic must not depend on NVIDIA SDK-specific
  formats.
- Private local image storage behind a replaceable interface; configurable
  upload limit and retention/deletion policy.
- API prefix `/api`; development health endpoint must reveal provider mode but
  never secrets.

## Working conventions

- Use the repository root as the source of truth and keep documentation close
  to the code it describes.
- Prefer small, typed modules and explicit schemas over implicit dictionaries.
- Add tests with each implementation milestone. At minimum cover validation,
  provider failure handling, provenance, persistence boundaries, and safety.
- Run the project formatter/linter and test suite after each milestone once the
  tools exist. If a tool is unavailable, report it rather than claiming a pass.
- Keep `.env.example` free of real credentials. Real `.env` files and private
  uploads must remain ignored.

## Current repository baseline (M1)

- Local checkout: `/Users/mvfernando/Documents/ChatGPT/fieldops-ai`.
- Git branch: `main`; no commits and no configured remote at audit time.
- Backend foundation is under `backend/`, with a Python 3.12 target, FastAPI,
  Pydantic schemas, mock and NVIDIA providers, image validation,
  health/analyse routes, and tests. There is still no frontend, database
  persistence, or user authentication. The NVIDIA live smoke test is pending a
  local key in `backend/.env`.
- Python 3.14.2 remains the system runtime. Python 3.12.16 is managed by uv and
  used only by `backend/.venv`. Node/npm are not required for M1. Ruff and
  pytest run through the project environment.
- GitHub repository: `mvfernando/fieldops-ai`, public, empty apart from its
  initial README; the authenticated account has admin/push permissions.

## Scope of the current task

Milestone 1 is complete. Milestone 2 provider code is present for the approved
model, but it is not considered live-verified until a local synthetic-data
smoke test succeeds. Do not add frontend or persistence code until the user
reviews the M2 provider result.
