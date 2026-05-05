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


async def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    client = await Client.connect(settings.temporal_address)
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
