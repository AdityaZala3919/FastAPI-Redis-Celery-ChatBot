from celery_app import celery
import redis
import json
import hashlib
import time
import os

redis_client = redis.Redis(host="localhost", port=6379, decode_responses=True)


def hash_text(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


@celery.task(bind=True, max_retries=3)
def generate_embedding_task(self, user_id: str, text: str):

    try:
        text_hash = hash_text(text)
        embedding_key = f"embedding:{text_hash}"

        # --------------------------
        # ✔ Idempotency Check
        # --------------------------
        existing = redis_client.get(embedding_key)
        if existing:
            return {
                "status": "already_exists",
                "embedding_key": embedding_key
            }

        # --------------------------
        # Simulate Embedding Creation
        # --------------------------
        # Replace this with actual embedding model
        fake_embedding = [len(text) * 0.01] * 768

        # --------------------------
        # ✔ Result Storage Strategy
        # Store in Redis / DB
        # NOT in Celery result backend
        # --------------------------
        redis_client.set(
            embedding_key,
            json.dumps(fake_embedding),
            ex=86400  # 24 hour TTL
        )

        return {
            "status": "success",
            "embedding_key": embedding_key
        }

    except Exception as e:
        # ✔ Retry Behavior
        raise self.retry(exc=e, countdown=5)
