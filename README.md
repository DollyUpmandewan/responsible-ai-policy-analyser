# EU AI Act Policy Analyzer

An internal MVP for comparing an organization's policy PDF against core EU AI Act obligations. Upload a policy, review structured compliance findings and suggested measures, then generate an updated policy draft in Markdown or DOCX.

> The output is a draft compliance aid, not legal advice.

## What It Does

- Accepts text-based English policy PDFs up to 50 MB.
- Extracts and chunks policy text while retaining page references.
- Retrieves relevant evidence for a library of core EU AI Act obligations.
- Uses Google Gemini (`gemini-3.1-flash-lite`) to identify gaps or conflicts and propose remediation clauses.
- Generates a findings report and an updated policy draft for download.
- Detects scanned or low-text PDFs and reports that OCR is required.

## Stack

- Backend: FastAPI, SQLAlchemy, Alembic, PyMuPDF, Postgres, pgvector, Google GenAI SDK
- Frontend: Vite, React, TypeScript, Tailwind CSS, shadcn-style components
- LLM: `gemini-3.1-flash-lite`
- Embeddings: local `sentence-transformers/all-MiniLM-L6-v2`
- Database: Postgres with pgvector, run through Docker Compose

## Prerequisites

- Python 3.11 or later
- Node.js 20 or later
- Docker Desktop
- A Google AI Studio API key with access to the configured Gemini model

## Configuration

Copy the example environment file and set your API key:

```powershell
Copy-Item .env.example .env
```

```dotenv
GOOGLE_API_KEY=your_google_ai_studio_key
GEMINI_MODEL=gemini-3.1-flash-lite
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/policy_analyzer
EMBEDDING_MODEL_NAME=sentence-transformers/all-MiniLM-L6-v2
MAX_UPLOAD_MB=50
BACKEND_CORS_ORIGINS=http://localhost:5173
```

`.env` is ignored by Git. Do not commit API keys or other credentials.

## Run Locally

Start Postgres with pgvector:

```powershell
docker compose up -d
```

Install backend dependencies and apply the schema migration:

```powershell
Set-Location backend
python -m pip install -e .[dev]
python -m alembic upgrade head
```

Run the backend in one terminal:

```powershell
Set-Location backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Run the frontend in another terminal:

```powershell
Set-Location frontend
npm install
npm run dev
```

Open `http://localhost:5173`. The FastAPI OpenAPI interface is available at `http://localhost:8000/docs`.

To stop the database container:

```powershell
docker compose down
```

## Workflow

1. Upload a policy PDF from the analyzer workspace.
2. Start the analysis after the upload completes.
3. Review the findings, including policy evidence, EU AI Act references, severity, recommendations, and suggested clauses.
4. Generate an updated draft.
5. Download the draft as Markdown or DOCX.

The repository includes a text-based sample at `samples/test_ai_policy_for_eu_ai_act.pdf`.

## API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `POST` | `/api/policies` | Upload a policy PDF. |
| `GET` | `/api/policies` | List uploaded policies. |
| `POST` | `/api/policies/{policy_id}/analyze` | Run an analysis. |
| `GET` | `/api/analyses/{analysis_id}` | Read analysis status and summary. |
| `GET` | `/api/analyses/{analysis_id}/findings` | Read structured findings. |
| `GET` | `/api/analyses/{analysis_id}/report` | Read the narrative report. |
| `POST` | `/api/analyses/{analysis_id}/draft` | Generate an updated draft. |
| `GET` | `/api/drafts/{draft_id}/download?format=md|docx` | Download a generated draft. |

## VS Code Tasks

The workspace provides tasks for starting and stopping dependencies, installing each service, migrations, backend and frontend development servers, backend linting, and frontend builds. Use **Terminal: Run Task** and select the relevant `deps:*`, `backend:*`, or `frontend:*` task.

## Version 1 Limits

- English, text-based PDFs are supported. Scanned PDFs need OCR before analysis.
- The app has no authentication and is intended for private/internal use.
- The obligation library focuses on core EU AI Act duties: prohibited practices, high-risk systems, GPAI, transparency, risk management, governance, documentation, logging, human oversight, accuracy, cybersecurity, and post-market monitoring.
