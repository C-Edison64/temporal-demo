from app.models import EnrichmentResult, LeadInput, RouteDecision, ScoreResult

HIGH_INTENT_SIGNALS = {"booked_meeting", "cloud_signup", "tutorial_completed"}


def score_lead_data(
    lead: LeadInput,
    enrichment: EnrichmentResult,
    signal_type: str | None = None,
) -> ScoreResult:
    score = 20
    reasons: list[str] = ["Inbound technical request"]

    if lead.cloud_interest:
        score += 15
        reasons.append("Interested in Temporal Cloud")

    if lead.tutorial_completed:
        score += 15
        reasons.append("Completed tutorial")

    if lead.api_activity_count >= 10:
        score += 20
        reasons.append("Meaningful API activity")
    elif lead.api_activity_count >= 3:
        score += 10
        reasons.append("Early API activity")

    if lead.team_size >= 25:
        score += 15
        reasons.append("Larger technical team")
    elif lead.team_size >= 8:
        score += 8
        reasons.append("Team likely large enough for shared workflow needs")

    if lead.urgency.lower() == "high":
        score += 15
        reasons.append("High urgency")
    elif lead.urgency.lower() == "medium":
        score += 8
        reasons.append("Medium urgency")

    if enrichment.segment == "enterprise":
        score += 15
        reasons.append("Enterprise-sized company signal")
    elif enrichment.segment == "growth":
        score += 8
        reasons.append("Growth-stage company signal")

    if signal_type in HIGH_INTENT_SIGNALS:
        score += 20
        reasons.append(f"High-intent signal: {signal_type}")
    elif signal_type == "developer_replied":
        score += 10
        reasons.append("Developer replied")
    elif signal_type == "not_fit":
        score -= 60
        reasons.append("Marked not a current fit")

    bounded_score = max(0, min(score, 100))
    return ScoreResult(score=bounded_score, pql=bounded_score >= 65, reasons=reasons)


def route_lead_data(
    lead: LeadInput,
    score: ScoreResult,
    signal_type: str | None = None,
) -> RouteDecision:
    if signal_type == "not_fit":
        return RouteDecision(
            owner="Nurture",
            priority="low",
            next_action="Send product education sequence",
            rationale="Developer indicated this is not an active opportunity.",
        )

    if signal_type == "booked_meeting":
        return RouteDecision(
            owner="Account Executive + Solutions Architect",
            priority="urgent",
            next_action="Prepare discovery notes and technical qualification questions",
            rationale="Meeting booked after technical engagement.",
        )

    if score.score >= 80:
        return RouteDecision(
            owner="Account Executive + Solutions Architect",
            priority="high",
            next_action="Offer technical discovery call",
            rationale="Strong commercial and technical intent signals.",
        )

    if score.pql:
        return RouteDecision(
            owner="Technical BDR",
            priority="medium",
            next_action="Send tailored follow-up and ask about production timeline",
            rationale="Qualified product signal but needs business context.",
        )

    if "python" in lead.use_case.lower() or "sdk" in lead.use_case.lower():
        return RouteDecision(
            owner="Developer Relations",
            priority="medium",
            next_action="Point to SDK sample and invite technical questions",
            rationale="Developer appears to need implementation guidance before sales routing.",
        )

    return RouteDecision(
        owner="Nurture",
        priority="low",
        next_action="Send durable execution learning path",
        rationale="Useful technical fit but not enough buying or usage signal yet.",
    )
