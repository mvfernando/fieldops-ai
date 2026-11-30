# FieldOps AI

Turn field observations into structured maintenance records.

This repository contains the backend foundation for the MVP. The application
accepts a synthetic maintenance image and a short description, produces a
structured draft with clear provenance and uncertainty, and requires human
review before saving.

## Current status

Milestones 0, 1, 2 and 3 are complete. Milestone 4 now includes a browser UI
served by FastAPI. The NVIDIA provider passed a live smoke test with synthetic
data. See:

- [`AGENTS.md`](AGENTS.md) — project rules and current audit baseline
- [`docs/IMPLEMENTATION_PLAN.md`](docs/IMPLEMENTATION_PLAN.md) — M0/M1 plan,
  risks, assumptions, and decisions requiring confirmation
- [`docs/AUTHENTICATION.md`](docs/AUTHENTICATION.md) — current authentication
  status and planned credential/token handling
- Complete product specification: the user-provided
  `/Users/mvfernando/Downloads/FieldOps_AI_Project_Spec_for_Codex.md`.

## Intended provider modes

`mock` remains the default development mode and works without credentials.
The NVIDIA provider is now implemented behind `AI_PROVIDER=nvidia` using
`nvidia/nemotron-3-nano-omni-30b-a3b-reasoning`; its live smoke test still
requires a locally configured key and synthetic images only. It sends inline
image data, requests JSON, disables visible reasoning, and validates the
response server-side.

## Local setup (Milestone 1)

The backend targets Python 3.12 and uses a project-local environment managed
by `uv`. These commands do not modify the system Python:

```bash
export PATH="/Users/mvfernando/.local/bin:$PATH"
cd /Users/mvfernando/Documents/ChatGPT/fieldops-ai/backend
uv venv --python 3.12 .venv
uv sync --dev
uv run alembic upgrade head
cp ../.env.example .env
uv run uvicorn app.main:app --reload
```

The web app is then available at `http://127.0.0.1:8000/`; the API is available
under `http://127.0.0.1:8000/api`. Check
`http://127.0.0.1:8000/api/health` or the development OpenAPI page at
`http://127.0.0.1:8000/docs`.

Run the checks with:

```bash
cd /Users/mvfernando/Documents/ChatGPT/fieldops-ai/backend
uv run ruff format --check app tests
uv run ruff check app tests
uv run pytest
```

The analysis endpoint accepts a multipart image and description at
`POST /api/analyse` and does not persist observations. A reviewed result can be
confirmed through `POST /api/observations`, then listed through
`GET /api/observations`. Keep `AI_PROVIDER=mock` for local development without
credentials; use `AI_PROVIDER=nvidia` only after configuring a local key and
synthetic test data.

## Safety boundary

FieldOps AI assists with documenting observations. It is not a technician, an
electrician, a gas engineer, a safety inspector, or a diagnostic service. It
must not provide repair instructions or certify safety. Only synthetic data is
allowed in the demonstration.
