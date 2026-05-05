from datetime import timedelta

from temporalio import workflow
from temporalio.common import RetryPolicy

from app.models import (
    FollowUpRequest,
    LeadEvent,
    LeadInput,
    LeadSignal,
    LeadState,
    RecommendationRequest,
    RouteRequest,
    ScoreRequest,
)

with workflow.unsafe.imports_passed_through():
    from app.activities import (
        enrich_lead,
        recommend_resources,
        route_lead,
        score_lead,
        send_follow_up,
    )


ACTIVITY_TIMEOUT = timedelta(seconds=30)
RETRY_POLICY = RetryPolicy(
    initial_interval=timedelta(seconds=1),
    maximum_interval=timedelta(seconds=5),
    maximum_attempts=4,
)


@workflow.defn
class LeadQualificationWorkflow:
    def __init__(self) -> None:
        self.state = LeadState()
        self._signal_received = False

    @workflow.run
    async def run(self, lead: LeadInput) -> LeadState:
        self.state = LeadState(lead=lead, status="running", stage="started")
        self._event("workflow_started", "Lead qualification workflow started.")

        self.state.stage = "enriching"
        self._event("enrichment_started", "Calling external enrichment service.")
        enrichment = await workflow.execute_activity(
            enrich_lead,
            lead,
            start_to_close_timeout=ACTIVITY_TIMEOUT,
            retry_policy=RETRY_POLICY,
        )
        self.state.enrichment = enrichment
        self._event("enrichment_completed", enrichment.summary)

        await self._score_recommend_and_route(signal_type=None)

        self.state.status = "waiting"
        self.state.stage = "waiting_for_signal"
        self._event("waiting_for_signal", "Waiting for developer reply or product signal.")

        for follow_up_number in range(1, 3):
            try:
                await workflow.wait_condition(
                    lambda: self._signal_received,
                    timeout=timedelta(seconds=lead.follow_up_delay_seconds),
                )
                break
            except TimeoutError:
                self.state.follow_up_count = follow_up_number
                result = await workflow.execute_activity(
                    send_follow_up,
                    FollowUpRequest(
                        lead=lead,
                        follow_up_number=follow_up_number,
                        last_status=self.state.status,
                    ),
                    start_to_close_timeout=ACTIVITY_TIMEOUT,
                    retry_policy=RETRY_POLICY,
                )
                self._event("follow_up_sent", result.message)

        if self._signal_received and self.state.last_signal:
            self.state.status = "engaged"
            self.state.stage = "processing_signal"
            self._event(
                "signal_processing_started",
                f"Processing signal: {self.state.last_signal.signal_type}.",
            )
            await self._score_recommend_and_route(self.state.last_signal.signal_type)
            if self.state.last_signal.signal_type == "not_fit":
                self.state.status = "closed_not_fit"
                self.state.stage = "completed"
            elif self.state.route and self.state.route.priority in {"high", "urgent"}:
                self.state.status = "qualified"
                self.state.stage = "routed"
            else:
                self.state.status = "engaged"
                self.state.stage = "routed"
            self._event("workflow_completed", "Lead routed after human or product signal.")
        else:
            self.state.status = "nurture"
            self.state.stage = "completed"
            await self._score_recommend_and_route(signal_type=None)
            self._event("workflow_completed", "No signal received; lead moved to nurture.")

        return self.state

    @workflow.signal
    async def record_signal(self, signal: LeadSignal) -> None:
        self.state.last_signal = signal
        self._signal_received = True
        self._event(
            "signal_received",
            f"Received {signal.signal_type}: {signal.notes or 'no notes'}",
        )

    @workflow.query
    def get_state(self) -> LeadState:
        return self.state

    async def _score_recommend_and_route(self, signal_type: str | None) -> None:
        if not self.state.lead or not self.state.enrichment:
            return

        self.state.stage = "scoring"
        score = await workflow.execute_activity(
            score_lead,
            ScoreRequest(
                lead=self.state.lead,
                enrichment=self.state.enrichment,
                signal_type=signal_type,
            ),
            start_to_close_timeout=ACTIVITY_TIMEOUT,
            retry_policy=RETRY_POLICY,
        )
        self.state.score = score
        self._event("lead_scored", f"Lead scored {score.score}; PQL={score.pql}.")

        self.state.stage = "recommending_resources"
        self.state.resources = await workflow.execute_activity(
            recommend_resources,
            RecommendationRequest(lead=self.state.lead, score=score),
            start_to_close_timeout=ACTIVITY_TIMEOUT,
            retry_policy=RETRY_POLICY,
        )
        self._event("resources_recommended", f"Recommended {len(self.state.resources)} resources.")

        self.state.stage = "routing"
        self.state.route = await workflow.execute_activity(
            route_lead,
            RouteRequest(lead=self.state.lead, score=score, signal_type=signal_type),
            start_to_close_timeout=ACTIVITY_TIMEOUT,
            retry_policy=RETRY_POLICY,
        )
        self._event("lead_routed", f"Routed to {self.state.route.owner}.")

    def _event(self, event_type: str, message: str) -> None:
        self.state.events.append(
            LeadEvent(
                event_type=event_type,
                message=message,
                at=workflow.now().isoformat(),
            )
        )
