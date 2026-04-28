"""
main.py
-------
FastAPI application entry point for the
AI-Powered Customer Support Chatbot Platform.

Run:
    uvicorn main:app --reload --host 0.0.0.0 --port 5000
"""

import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import socketio

from backend.database import connect_db, disconnect_db
from backend.routes.chat      import router as chat_router
from backend.routes.admin     import router as admin_router
from backend.routes.analytics import router as analytics_router
from backend.routes.agent     import router as agent_router
from backend.routes.auth      import router as auth_router
from backend.socket_manager   import sio

# ── Lifespan (startup / shutdown) ────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_db()
    print("✅ MongoDB connected")
    yield
    await disconnect_db()
    print("🔴 MongoDB disconnected")

# ── App ───────────────────────────────────────────────────────
app = FastAPI(
    title="AI-Powered Customer Support Chatbot Platform",
    description="Python/FastAPI backend with Rasa NLP, MongoDB, Redis, and Socket.IO",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────
app.include_router(auth_router,      prefix="/api/auth",      tags=["Auth"])
app.include_router(chat_router,      prefix="/api/chat",      tags=["Chat"])
app.include_router(admin_router,     prefix="/api/admin",     tags=["Admin"])
app.include_router(analytics_router, prefix="/api/analytics", tags=["Analytics"])
app.include_router(agent_router,     prefix="/api/agent",     tags=["Agent"])

# ── Mount Socket.IO ───────────────────────────────────────────
socket_app = socketio.ASGIApp(sio, other_asgi_app=app)

@app.get("/health", tags=["Health"])
async def health():
    return {"status": "ok", "service": "chatbot-platform-python"}

# ── Run directly ──────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:socket_app", host="0.0.0.0", port=5000, reload=True)
