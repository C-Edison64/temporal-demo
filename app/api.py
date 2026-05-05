from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Literal
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from temporalio.client import Client
from temporalio.exceptions import TemporalError, WorkflowAlreadyStartedError

from app.config import settings
from app.models import LeadInput, LeadSignal
from app.workflows import LeadQualificationWorkflow


class LeadCreateRequest(BaseModel):
    name: str = "Avery Developer"
    email: str = "avery@example.dev"
    company: str = "Example Systems"
    role: str = "Platform Engineer"
    use_case: str = "Replace fragile queue retries with durable Python workflows"
    urgency: Literal["low", "medium", "high"] = "medium"
    team_size: int = Field(default=12, ge=1, le=10000)
    cloud_interest: bool = True
    tutorial_completed: bool = False
    api_activity_count: int = Field(default=3, ge=0, le=100000)
    force_flaky_enrichment: bool = True
    follow_up_delay_seconds: int = Field(default=20, ge=5, le=3600)


class LeadStartResponse(BaseModel):
    lead_id: str
    workflow_id: str
    temporal_web_url: str


class SignalRequest(BaseModel):
    signal_type: Literal[
        "developer_replied",
        "tutorial_completed",
        "cloud_signup",
        "booked_meeting",
        "not_fit",
    ]
    notes: str = ""


app = FastAPI(title="Temporal Lead Concierge")
_client: Client | None = None
STATIC_INDEX = Path(__file__).parent / "static" / "index.html"


async def get_client() -> Client:
    global _client
    if _client is None:
        _client = await Client.connect(settings.temporal_address)
    return _client


def workflow_id_for(lead_id: str) -> str:
    if lead_id.startswith(f"{settings.workflow_id_prefix}-"):
        return lead_id
    return f"{settings.workflow_id_prefix}-{lead_id}"


def state_to_dict(state: object) -> dict:
    if is_dataclass(state):
        return asdict(state)
    if isinstance(state, dict):
        return state
    return {"state": state}


@app.get("/", response_class=HTMLResponse)
async def index() -> str:
    return STATIC_INDEX.read_text(encoding="utf-8")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "temporal_address": settings.temporal_address}


@app.post("/api/leads", response_model=LeadStartResponse)
async def start_lead(request: LeadCreateRequest) -> LeadStartResponse:
    client = await get_client()
    lead_id = uuid4().hex[:10]
    workflow_id = workflow_id_for(lead_id)
    lead = LeadInput(lead_id=lead_id, **request.model_dump())

    try:
        await client.start_workflow(
            LeadQualificationWorkflow.run,
            lead,
            id=workflow_id,
            task_queue=settings.task_queue,
        )
    except WorkflowAlreadyStartedError as exc:
        raise HTTPException(status_code=409, detail="Lead workflow already exists") from exc
    except TemporalError as exc:
        raise HTTPException(status_code=503, detail=f"Temporal unavailable: {exc}") from exc

    return LeadStartResponse(
        lead_id=lead_id,
        workflow_id=workflow_id,
        temporal_web_url=f"http://localhost:8233/namespaces/default/workflows/{workflow_id}",
    )


@app.get("/api/leads/{lead_id}")
async def get_lead(lead_id: str) -> dict:
    client = await get_client()
    handle = client.get_workflow_handle(workflow_id_for(lead_id))
    try:
        state = await handle.query(LeadQualificationWorkflow.get_state)
    except TemporalError as exc:
        raise HTTPException(status_code=404, detail=f"Workflow not found: {exc}") from exc
    return state_to_dict(state)


@app.post("/api/leads/{lead_id}/signals")
async def signal_lead(lead_id: str, request: SignalRequest) -> dict[str, str]:
    client = await get_client()
    handle = client.get_workflow_handle(workflow_id_for(lead_id))
    try:
        await handle.signal(
            LeadQualificationWorkflow.record_signal,
            LeadSignal(signal_type=request.signal_type, notes=request.notes),
        )
    except TemporalError as exc:
        raise HTTPException(status_code=404, detail=f"Workflow not found: {exc}") from exc
    return {"status": "signal_sent", "signal_type": request.signal_type}
