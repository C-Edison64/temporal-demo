import asyncio
import logging

from temporalio.client import Client
from temporalio.worker import Worker

from app.activities import (
    enrich_lead,
    recommend_resources,
    route_lead,
    score_lead,
    send_follow_up,
)
from app.config import settings
from app.workflows import LeadQualificationWorkflow

logger = logging.getLogger(__name__)


async def connect_temporal(max_attempts: int = 30, delay_seconds: float = 2.0) -> Client:
    for attempt in range(1, max_attempts + 1):
        try:
            return await Client.connect(settings.temporal_address)
        except Exception as exc:
            if attempt == max_attempts:
                raise
            logger.info(
                "Temporal unavailable at %s; retrying connection %s/%s after %s",
                settings.temporal_address,
                attempt,
                max_attempts,
                type(exc).__name__,
            )
            await asyncio.sleep(delay_seconds)

    raise RuntimeError("unreachable")


async def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    client = await connect_temporal()
    worker = Worker(
        client,
        task_queue=settings.task_queue,
        workflows=[LeadQualificationWorkflow],
        activities=[
            enrich_lead,
            score_lead,
            recommend_resources,
            route_lead,
            send_follow_up,
        ],
    )
    print(
        f"Worker listening on {settings.temporal_address} "
        f"task queue '{settings.task_queue}'"
    )
    await worker.run()


if __name__ == "__main__":
    asyncio.run(main())
