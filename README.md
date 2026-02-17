# 🚀 FastAPI-Redis-Celery-ChatBot

> A simple chatbot API using FastAPI, Redis, and Celery for async processing and caching.

---

## 📖 Description
- This project provides a chatbot API built with FastAPI, leveraging Redis for caching, rate limiting, and leaderboard tracking, and Celery for background task processing.
- It exists to demonstrate scalable, production-ready patterns for building AI-powered chatbots with Python.
- It solves the problem of efficiently handling chat requests, caching responses, tracking usage, and offloading heavy tasks asynchronously.

---

## 🎯 Objectives
- Provide a scalable chatbot API with async processing.
- Demonstrate Redis data structures for caching, rate limiting, and analytics.
- Integrate Celery for background task management.

---

## ✨ Features
- Chat endpoint with LLM integration and response caching.
- Rate limiting per user.
- Chat history and usage leaderboard.
- Background embedding generation with Celery.
- Active users tracking.

---

## 🧠 Key Concepts Demonstrated
- FastAPI async API design.
- Redis usage for caching, sets, lists, and sorted sets.
- Celery integration for background jobs.

---

## 🏗️ Architecture Overview
FastAPI handles HTTP requests and interacts with Redis for caching, rate limiting, and analytics. Heavy tasks (like embedding generation) are sent to Celery workers, which also use Redis as a broker and result backend.

```text
Client ──> FastAPI ──> Redis (cache, rate limit, history, leaderboard)
                   │
                   └─> Celery Worker ──> Redis (broker/backend)
```

**📂 Project Structure**  
```
.
├── main.py           # FastAPI app
├── celery_app.py     # Celery configuration
├── tasks.py          # Celery tasks
├── requirements.txt
```

---

## ⚙️ Setup Instructions

**Prerequisites**  
- Python 3.8+
- Redis server running locally

**Installation**  
- Clone the repo  
- Install dependencies  
- Start Redis server  
- Start Celery worker  
- Run FastAPI app

```sh
git clone https://github.com/yourusername/FastAPI-Redis-Celery-ChatBot.git
cd FastAPI-Redis-Celery-ChatBot
pip install -r requirements.txt
# Start Redis server (if not already running)
celery -A celery_app.celery worker --loglevel=info
uvicorn main:app --reload
```

---

## 🔑 Configuration

Environment variables or configuration details:  
- `GROQ_API_KEY` – API key for the LLM provider (set in a `.env` file)

---

## ▶️ Usage

How to run the project:  
- Start the FastAPI server and Celery worker as shown above.

Example request (chat endpoint):  
```
POST /chat
Form data:
  user_id: "user123"
  query: "Hello, how are you?"
```

Example response:  
```
{
  "choices": [
    {
      "message": {
        "content": "I'm an AI chatbot. How can I help you today?",
        "role": "assistant"
      }
    }
  ]
}
```

---

## 📝 Learnings

- How to combine FastAPI, Redis, and Celery for scalable AI APIs.
- Practical use of Redis data structures for real-world problems.
- Managing background tasks and caching in Python web apps.