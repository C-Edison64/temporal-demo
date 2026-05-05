from dataclasses import dataclass, field

SignalType = str


@dataclass
class LeadInput:
    lead_id: str
    name: str
    email: str
    company: str
    role: str
    use_case: str
    urgency: str = "medium"
    team_size: int = 5
    cloud_interest: bool = True
    tutorial_completed: bool = False
    api_activity_count: int = 0
    force_flaky_enrichment: bool = True
    follow_up_delay_seconds: int = 20


@dataclass
class LeadEvent:
    event_type: str
    message: str
    at: str


@dataclass
class LeadSignal:
    signal_type: SignalType
    notes: str = ""


@dataclass
class EnrichmentResult:
    domain: str
    segment: str
    likely_region: str
    technologies: list[str]
    summary: str


@dataclass
class ScoreRequest:
    lead: LeadInput
    enrichment: EnrichmentResult
    signal_type: SignalType | None = None


@dataclass
class ScoreResult:
    score: int
    pql: bool
    reasons: list[str]


@dataclass
class RecommendationRequest:
    lead: LeadInput
    score: ScoreResult


@dataclass
class ResourceRecommendation:
    title: str
    url: str
    reason: str


@dataclass
class RouteRequest:
    lead: LeadInput
    score: ScoreResult
    signal_type: SignalType | None = None


@dataclass
class RouteDecision:
    owner: str
    priority: str
    next_action: str
    rationale: str


@dataclass
class FollowUpRequest:
    lead: LeadInput
    follow_up_number: int
    last_status: str


@dataclass
class FollowUpResult:
    channel: str
    message: str


@dataclass
class LeadState:
    lead: LeadInput | None = None
    status: str = "not_started"
    stage: str = "created"
    enrichment: EnrichmentResult | None = None
    score: ScoreResult | None = None
    resources: list[ResourceRecommendation] = field(default_factory=list)
    route: RouteDecision | None = None
    last_signal: LeadSignal | None = None
    follow_up_count: int = 0
    events: list[LeadEvent] = field(default_factory=list)
