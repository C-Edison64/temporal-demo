import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    temporal_address: str = os.getenv("TEMPORAL_ADDRESS", "localhost:7233")
    task_queue: str = os.getenv("TEMPORAL_TASK_QUEUE", "lead-concierge")
    workflow_id_prefix: str = os.getenv("WORKFLOW_ID_PREFIX", "lead")


settings = Settings()
