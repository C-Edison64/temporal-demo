# Temporal Lead Concierge

Interview demo project for Temporal's Senior Technical Business Development Representative role.

The product will model a developer lead journey as a Temporal Workflow: intake, enrichment, scoring, tailored resource recommendations, human follow-up, and routing.

## Local Setup

Python dependencies are installed in the project virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Docker Desktop is required for the local Temporal server. In Codex, Docker commands may need approval because the sandbox cannot access the Docker daemon pipe directly.

## Current Tooling

- Git branch: `main`
- GitHub Codex account: `C-Edison64`
- Python: `.venv` using Python 3.12
- Backend dependencies: Temporal Python SDK, FastAPI, Uvicorn, Pydantic
- Test/lint tools: pytest, ruff

## Next Build Step

Scaffold the app:

- `app/workflows.py`: lead qualification workflow
- `app/activities.py`: enrichment, scoring, recommendations, routing
- `app/worker.py`: Temporal worker
- `app/api.py`: FastAPI endpoints
- `docker-compose.yml`: local Temporal server
- `tests/`: focused workflow and scoring tests
