# AI-Powered Customer Support Chatbot Platform (Python)

> Full-stack Python/FastAPI chatbot platform with Rasa NLP, MongoDB, Redis, Socket.IO

## Student Details
| Field | Value |
|-------|-------|
| Student Name | Amarjeet Kumar |
| Enrollment No. | O24MCA112250 |
| Program | MCA — Chandigarh University Online |
| Guide / Mentor | Vasanthi Chandran |
| GitHub | https://github.com/01amarrajput/chatbot-platform |

## Tech Stack (Python-based)
| Layer | Technology |
|-------|-----------|
| Backend API | Python 3.11 + FastAPI |
| NLP Engine | Rasa Open Source v3.x |
| Real-time | python-socketio |
| Database | MongoDB + Motor (async) |
| Cache | Redis (aioredis) |
| Auth | python-jose (JWT) + passlib |
| Frontend | React.js |
| Tests | Pytest + pytest-asyncio |
| Deploy | Docker + AWS |

## Project Structure
```
chatbot-platform/
├── main.py                          # FastAPI app entry point
├── requirements.txt
├── docker-compose.yml
├── .env.example
├── backend/
│   ├── config.py                    # Settings (pydantic-settings)
│   ├── database.py                  # MongoDB (Motor) + Redis
│   ├── socket_manager.py            # python-socketio
│   ├── routes/
│   │   ├── auth.py                  # Login / Register
│   │   ├── chat.py                  # Chat message endpoint
│   │   ├── admin.py                 # Intent management
│   │   ├── analytics.py             # Dashboard metrics
│   │   └── agent.py                 # Live agent
│   ├── services/
│   │   ├── intent_classifier.py     # Rasa HTTP API wrapper
│   │   ├── response_retriever.py    # Mustache template engine
│   │   ├── conversation_logger.py   # Async fire-and-forget logger
│   │   └── escalation_service.py    # Live agent handover
│   ├── models/
│   │   └── schemas.py               # Pydantic models
│   └── middleware/
│       └── auth.py                  # JWT + RBAC
├── nlp/
│   ├── config/config.yml            # Rasa pipeline
│   ├── config/domain.yml
│   ├── data/nlu.yml                 # Training data
│   └── seed_responses.py
├── frontend/                        # React.js chat widget
├── docker/                          # Dockerfiles
└── tests/
    └── test_services.py             # Pytest suite (15 tests)
```

## Quick Start
```bash
git clone https://github.com/01amarrajput/chatbot-platform.git
cd chatbot-platform
cp .env.example .env
docker-compose up -d
# Train Rasa model
docker exec rasa-server rasa train
# Seed responses
docker exec chatbot-backend python nlp/seed_responses.py
# App running at http://localhost:3000
```

## Run Tests
```bash
pip install -r requirements.txt
pytest tests/ -v
```

## Key Results
| Metric | Achieved |
|--------|----------|
| Intent Accuracy | 87.3% |
| Avg Response Time | 1.4s |
| Uptime (30 days) | 99.7% |
| Load Test (500 users) | 94.8% < 2s |
# chatbot-platform
