"""
main.py — FastAPI application entry point.
Registers all routers, middleware, WebSocket, and lifecycle events.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import socketio

from config import settings
from database import connect_db, close_db, connect_redis, close_redis
from routes import chat, admin, analytics, agent

# ── FastAPI App ───────────────────────────────────────────────────────
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    description="AI-Powered Customer Support Chatbot Platform — Python Backend",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS ──────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Socket.IO (real-time live agent) ─────────────────────────────────
sio = socketio.AsyncServer(async_mode="asgi", cors_allowed_origins="*")
socket_app = socketio.ASGIApp(sio, app)

@sio.event
async def connect(sid, environ):
    print(f"🔌 Client connected: {sid}")

@sio.event
async def disconnect(sid):
    print(f"🔌 Client disconnected: {sid}")

@sio.event
async def join_conversation(sid, conversation_id):
    await sio.enter_room(sid, f"conv_{conversation_id}")
    print(f"👤 Client {sid} joined conversation {conversation_id}")

@sio.event
async def join_agent_room(sid, agent_id):
    await sio.enter_room(sid, "agent_room")
    print(f"🧑‍💼 Agent {agent_id} joined agent room")

@sio.event
async def agent_message(sid, data):
    """Relay agent message to the user's conversation room."""
    conversation_id = data.get("conversationId")
    await sio.emit("bot_response", {
        "text":      data.get("message"),
        "sender":    "agent",
        "agentId":   data.get("agentId"),
        "timestamp": data.get("timestamp"),
    }, room=f"conv_{conversation_id}")

# Attach sio to app state so routes can access it
app.state.sio = sio

# ── Routers ───────────────────────────────────────────────────────────
app.include_router(chat.router,      prefix="/api/chat",      tags=["Chat"])
app.include_router(admin.router,     prefix="/api/admin",     tags=["Admin"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["Analytics"])
app.include_router(agent.router,     prefix="/api/agent",     tags=["Agent"])

# ── Lifecycle ─────────────────────────────────────────────────────────
@app.on_event("startup")
async def startup():
    await connect_db()
    await connect_redis()
    print(f"🚀 {settings.APP_NAME} v{settings.VERSION} started")

@app.on_event("shutdown")
async def shutdown():
    await close_db()
    await close_redis()

# ── Health ────────────────────────────────────────────────────────────
@app.get("/health", tags=["Health"])
async def health():
    return {"status": "ok", "app": settings.APP_NAME, "version": settings.VERSION}

# ── Run ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:socket_app", host="0.0.0.0", port=8000, reload=settings.DEBUG)
