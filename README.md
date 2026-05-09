# Temporal Lead Concierge

Interview demo project for Temporal's Senior Technical Business Development Representative role.

The product will model a developer lead journey as a Temporal Workflow: intake, enrichment, scoring, tailored resource recommendations, human follow-up, and routing.

Interview prep docs:

- [Demo script](DEMO_SCRIPT.md)
- [Architecture diagram](docs/architecture.md)
- [Temporal learning guide](docs/learning-guide.md)
- [Review notes](docs/review-notes.md)

## Local Setup

Python dependencies are installed in the project virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Docker Desktop is required for the local Temporal server. In Codex, Docker commands may need approval because the sandbox cannot access the Docker daemon pipe directly.

Copy `.env.example` to `.env` if you want to override defaults.

## Run The Demo

Start Temporal:

```powershell
.\scripts\start_temporal.ps1
```

Start the worker:

```powershell
.\scripts\start_worker.ps1
```

Start the API and UI:

```powershell
.\scripts\start_api.ps1
```

Open:

- Demo UI: http://127.0.0.1:8000
- Temporal Web: http://localhost:8233

You can also start the full local stack in the background:

```powershell
.\scripts\start_demo.ps1
```

Logs are written to `logs/`.

Check whether the local demo is reachable:

```powershell
.\scripts\check_demo.ps1
```

## Current Tooling

- Git branch: `main`
- GitHub Codex account: `C-Edison64`
- Python: `.venv` using Python 3.12
- Backend dependencies: Temporal Python SDK, FastAPI, Uvicorn, Pydantic
- Test/lint tools: pytest, ruff

## Demo Flow

The first vertical slice shows:

- A lead intake form starts a Temporal Workflow.
- Enrichment intentionally fails twice, then succeeds through Temporal retries.
- The workflow scores the lead, recommends resources, and routes the next action.
- The workflow waits for a human/product Signal.
- Signal buttons simulate developer reply, tutorial completion, Cloud signup, booked meeting, or not fit.
- The status page queries live workflow state.
- Temporal Web shows the durable execution history.

For a deeper study path, use the [Temporal learning guide](docs/learning-guide.md). It explains what the demo would look like without Temporal and maps each Temporal concept to the source code.

## Quality Checks

```powershell
.\.venv\Scripts\python.exe -m ruff check app tests
.\.venv\Scripts\python.exe -m pytest
```
