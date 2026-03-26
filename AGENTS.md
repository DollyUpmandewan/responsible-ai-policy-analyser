# Agent Progress Notes

## Current State

- Greenfield EU AI Act Policy Analyzer app has been scaffolded.
- Backend is FastAPI with SQLAlchemy, Alembic, Postgres/pgvector, PyMuPDF PDF extraction, local sentence-transformer embeddings, Gemini structured analysis, findings/report endpoints, and Markdown/DOCX draft generation.
- Frontend is Vite + React + TypeScript with shadcn-style source components and the main upload/analyze/review/draft workflow.
- Docker Compose starts `pgvector/pgvector:pg16` as `policy-analyzer-postgres` on port `5432`.
- VS Code tasks exist for dependency startup, backend/frontend install, migrations, dev servers, backend lint, and frontend build.
- A local `.env` file was created with the provided Google API key and defaults. `.env` is ignored by git.
- Sample upload files exist in `samples/`:
  - `test_ai_policy_for_eu_ai_act.pdf`
  - `test_ai_policy_for_eu_ai_act.md`

## Verification Completed

- `npm.cmd install` completed for the frontend.
- `npm.cmd run build` completed successfully.
- `python -m pip install -e .[dev]` completed for the backend.
- `python -m ruff check app` completed successfully.
- `python -c "import app.main; print(app.main.app.title)"` imported the app successfully.
- `docker compose up -d` pulled and started Postgres/pgvector.
- `python -m alembic upgrade head` applied the initial schema migration.
- Backend `/health` returned `{"status":"ok"}` when the server was running.
- The sample PDF was verified as text-extractable: 2 pages and 4,223 extracted characters.

## User Preferences / Decisions

- Do not add tests right now.
- Use shadcn guidance for UI work. Relevant local file: `.agents/skills/shadcn/SKILL.md`.
- Use `python -m uvicorn` and `python -m alembic` instead of bare `uvicorn`/`alembic`, because the Python Scripts directory is not on PATH.
- User wants to run backend/frontend themselves; ports `8000` and `5173` were checked and found clear after shutdown requests.

## Important Files

- Backend API routes: `backend/app/api/routes.py`
- Backend orchestration: `backend/app/services/analysis.py`
- Gemini integration: `backend/app/services/gemini.py`
- Draft generation: `backend/app/services/draft.py`
- SQLAlchemy models: `backend/app/models.py`
- Migration: `backend/alembic/versions/20260703_0001_initial.py`
- Frontend main app: `frontend/src/App.tsx`
- API client: `frontend/src/lib/api.ts`
- VS Code tasks: `.vscode/tasks.json`
- Setup docs: `README.md`

## Notes For Future Agents

- Avoid adding test files unless the user explicitly asks; earlier test stubs were removed.
- Build/install artifacts may exist, including `backend/*.egg-info`, `frontend/*.tsbuildinfo`, and generated Vite config declaration/build files. Do not assume they are hand-authored source.
- Browser plugin was requested but not exposed as a callable tool in this session; only HTTP/build checks were possible.
- Documents plugin mention exposed `node_repl`, which was used to create the sample PDF and Markdown source.
- `npm install` reported 2 frontend audit issues; no remediation was requested.
