from fastapi import FastAPI, Form, HTTPException
from contextlib import asynccontextmanager
from redis.asyncio import Redis
from litellm import acompletion
import httpx
import json
import os
import hashlib
import time
from dotenv import load_dotenv
from tasks import generate_embedding_task
from celery.result import AsyncResult


load_dotenv()
LLM_API_KEY = os.getenv("GROQ_API_KEY")

REDIS_HOST = "localhost"
REDIS_PORT = 6379

# --------------------------
# Lifespan Setup
# --------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.redis = Redis(
        host=REDIS_HOST,
        port=REDIS_PORT,
        decode_responses=True
    )
    app.state.http_client = httpx.AsyncClient()
    yield
    await app.state.redis.close()
    await app.state.http_client.aclose()

app = FastAPI(lifespan=lifespan)

# --------------------------
# Utility Functions
# --------------------------

def hash_prompt(prompt: str) -> str:
    return hashlib.sha256(prompt.encode()).hexdigest()


# --------------------------
# 1️⃣ Chat Endpoint
# --------------------------

@app.post("/chat")
async def chat(user_id: str = Form(), query: str = Form()):
    redis = app.state.redis

    # --------------------------
    # 🔹 Rate Limiting
    # --------------------------
    rate_key = f"rate_limit:{user_id}"
    request_count = await redis.incr(rate_key)

    if request_count == 1:
        await redis.expire(rate_key, 60)  # 60-second window

    if request_count > 20:
        raise HTTPException(status_code=429, detail="Rate limit exceeded")

    # --------------------------
    # 🔹 Track Active Users (Set)
    # --------------------------
    await redis.sadd("active_users", user_id)

    # --------------------------
    # 🔹 Cache LLM Response (String + TTL)
    # --------------------------
    prompt_hash = hash_prompt(query)
    cache_key = f"llm_cache:{prompt_hash}"

    cached = await redis.get(cache_key)
    if cached:
        response_data = json.loads(cached)
    else:
        response = await acompletion(
            model="groq/llama-3.1-8b-instant",
            api_key=LLM_API_KEY,
            messages=[{"content": query, "role": "user"}]
        )
        response_data = response.json()

        await redis.set(
            cache_key,
            json.dumps(response_data),
            ex=600  # 10 min cache
        )

    # --------------------------
    # 🔹 Conversation History (List)
    # --------------------------
    history_key = f"chat_history:{user_id}"

    await redis.rpush(history_key, json.dumps({
        "query": query,
        "timestamp": time.time()
    }))

    await redis.ltrim(history_key, -20, -1)  # keep last 20 messages

    # --------------------------
    # 🔹 Usage Leaderboard (Sorted Set)
    # --------------------------
    await redis.zincrby("user_usage_leaderboard", 1, user_id)

    return response_data


# --------------------------
# 2️⃣ Get Chat History
# --------------------------

@app.get("/history/{user_id}")
async def get_history(user_id: str):
    redis = app.state.redis
    history_key = f"chat_history:{user_id}"
    messages = await redis.lrange(history_key, 0, -1)
    return [json.loads(msg) for msg in messages]


# --------------------------
# 3️⃣ Active Users Endpoint
# --------------------------

@app.get("/active-users")
async def active_users():
    redis = app.state.redis
    users = await redis.smembers("active_users")
    return {"active_users": list(users)}


# --------------------------
# 4️⃣ Leaderboard Endpoint
# --------------------------

@app.get("/leaderboard")
async def leaderboard():
    redis = app.state.redis
    top_users = await redis.zrevrange(
        "user_usage_leaderboard",
        0,
        9,
        withscores=True
    )
    return {"leaderboard": top_users}


# --------------------------
# 5️⃣ Background Job Queue (Celery Ready)
# --------------------------

@app.post("/generate-embedding")
async def generate_embedding(user_id: str = Form(), text: str = Form()):

    task = generate_embedding_task.delay(user_id, text)

    return {
        "status": "processing",
        "task_id": task.id
    }

@app.get("/task-status/{task_id}")
async def task_status(task_id: str):

    result = AsyncResult(task_id)

    return {
        "task_id": task_id,
        "status": result.status
    }

@app.get("/task-result/{task_id}")
async def task_result(task_id: str):

    result = AsyncResult(task_id)

    if not result.ready():
        return {
            "status": result.status
        }

    return {
        "status": result.status,
        "result": result.result
    }
