from temporalio import activity

from app.models import (
    EnrichmentResult,
    FollowUpRequest,
    FollowUpResult,
    LeadInput,
    RecommendationRequest,
    ResourceRecommendation,
    RouteDecision,
    RouteRequest,
    ScoreRequest,
    ScoreResult,
)
from app.scoring import route_lead_data, score_lead_data


@activity.defn
async def enrich_lead(lead: LeadInput) -> EnrichmentResult:
    info = activity.info()
    if lead.force_flaky_enrichment and info.attempt < 3:
        activity.logger.warning(
            "Enrichment failed for %s on attempt %s",
            lead.lead_id,
            info.attempt,
        )
        raise RuntimeError(f"CRM enrichment timeout on attempt {info.attempt}")
    activity.logger.info("Enrichment succeeded for %s on attempt %s", lead.lead_id, info.attempt)

    domain = lead.email.split("@")[-1].lower() if "@" in lead.email else "unknown"
    segment = "startup"
    if lead.team_size >= 50 or any(word in domain for word in ["corp", "enterprise", "global"]):
        segment = "enterprise"
    elif lead.team_size >= 10:
        segment = "growth"

    technologies = ["Python", "FastAPI"]
    if "kubernetes" in lead.use_case.lower() or "cloud" in lead.use_case.lower():
        technologies.append("Kubernetes")
    if "queue" in lead.use_case.lower() or "retry" in lead.use_case.lower():
        technologies.append("Message queues")

    return EnrichmentResult(
        domain=domain,
        segment=segment,
        likely_region="North America",
        technologies=technologies,
        summary=f"{lead.company} is modeled as a {segment} account exploring {lead.use_case}.",
    )


@activity.defn
async def score_lead(request: ScoreRequest) -> ScoreResult:
    result = score_lead_data(request.lead, request.enrichment, request.signal_type)
    activity.logger.info("Lead %s scored %s", request.lead.lead_id, result.score)
    return result


@activity.defn
async def recommend_resources(
    request: RecommendationRequest,
) -> list[ResourceRecommendation]:
    resources = [
        ResourceRecommendation(
            title="Temporal Python SDK quickstart",
            url="https://docs.temporal.io/develop/python",
            reason="Matches the demo's Python implementation path.",
        ),
        ResourceRecommendation(
            title="Durable execution overview",
            url="https://docs.temporal.io/",
            reason="Frames why Temporal replaces brittle orchestration glue.",
        ),
    ]

    if request.lead.cloud_interest:
        resources.append(
            ResourceRecommendation(
                title="Temporal Cloud",
                url="https://temporal.io/cloud",
                reason="Lead asked about managed Temporal operations.",
            )
        )

    if request.score.pql:
        resources.append(
            ResourceRecommendation(
                title="Ask an Expert",
                url="https://temporal.io/ask-an-expert",
                reason="Lead has enough intent to justify direct technical follow-up.",
            )
        )

    return resources


@activity.defn
async def route_lead(request: RouteRequest) -> RouteDecision:
    return route_lead_data(request.lead, request.score, request.signal_type)


@activity.defn
async def send_follow_up(request: FollowUpRequest) -> FollowUpResult:
    return FollowUpResult(
        channel="email",
        message=(
            f"Follow-up {request.follow_up_number} sent to {request.lead.email}: "
            "shared tailored Temporal resources and asked about timeline."
        ),
    )
