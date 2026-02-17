from celery import Celery
import os

REDIS_URL = "redis://localhost:6379/0"

celery = Celery(
    "ai_worker",
    broker=REDIS_URL,
    backend=REDIS_URL
)

celery.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    task_acks_late=True,              # Important for retries
    worker_prefetch_multiplier=1,     # Better for ML tasks
    task_time_limit=300,              # Hard limit (5 min)
    task_soft_time_limit=250          # Soft limit
)