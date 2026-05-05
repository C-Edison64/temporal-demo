from app.models import EnrichmentResult, LeadInput
from app.scoring import route_lead_data, score_lead_data


def lead(**overrides: object) -> LeadInput:
    data = {
        "lead_id": "test-lead",
        "name": "Avery Developer",
        "email": "avery@example.dev",
        "company": "Example Systems",
        "role": "Platform Engineer",
        "use_case": "Durable Python workflows for queue retries",
        "urgency": "medium",
        "team_size": 12,
        "cloud_interest": True,
        "tutorial_completed": False,
        "api_activity_count": 3,
        "force_flaky_enrichment": False,
        "follow_up_delay_seconds": 20,
    }
    data.update(overrides)
    return LeadInput(**data)


def enrichment(segment: str = "growth") -> EnrichmentResult:
    return EnrichmentResult(
        domain="example.dev",
        segment=segment,
        likely_region="North America",
        technologies=["Python", "FastAPI"],
        summary="Example Systems is exploring durable execution.",
    )


def test_high_intent_signal_creates_pql() -> None:
    score = score_lead_data(
        lead(api_activity_count=12, tutorial_completed=True),
        enrichment("enterprise"),
        signal_type="cloud_signup",
    )

    assert score.pql is True
    assert score.score >= 80


def test_booked_meeting_routes_to_account_team() -> None:
    scored = score_lead_data(lead(api_activity_count=12), enrichment(), "booked_meeting")
    route = route_lead_data(lead(), scored, "booked_meeting")

    assert route.owner == "Account Executive + Solutions Architect"
    assert route.priority == "urgent"


def test_not_fit_sends_to_nurture() -> None:
    scored = score_lead_data(lead(), enrichment(), "not_fit")
    route = route_lead_data(lead(), scored, "not_fit")

    assert scored.pql is False
    assert route.owner == "Nurture"


def test_python_sdk_interest_routes_to_devrel_before_pql() -> None:
    low_intent_lead = lead(
        cloud_interest=False,
        api_activity_count=0,
        team_size=2,
        urgency="low",
        use_case="Need help choosing the Python SDK pattern",
    )
    scored = score_lead_data(low_intent_lead, enrichment("startup"))
    route = route_lead_data(low_intent_lead, scored)

    assert scored.pql is False
    assert route.owner == "Developer Relations"
