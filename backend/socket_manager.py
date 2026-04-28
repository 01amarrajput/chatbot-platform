import socketio

sio = socketio.AsyncServer(async_mode="asgi", cors_allowed_origins="*")

@sio.event
async def connect(sid, environ):
    print(f"🔌 Client connected: {sid}")

@sio.event
async def disconnect(sid):
    print(f"🔌 Client disconnected: {sid}")

@sio.event
async def join_conversation(sid, conversation_id):
    await sio.enter_room(sid, f"user_{conversation_id}")

@sio.event
async def join_agent_room(sid, agent_id):
    await sio.enter_room(sid, "agent_room")
    await sio.enter_room(sid, f"agent_{agent_id}")

@sio.event
async def agent_message(sid, data):
    conversation_id = data.get("conversationId")
    message         = data.get("message")
    agent_id        = data.get("agentId")
    await sio.emit("bot_response", {
        "text":      message,
        "sender":    "agent",
        "agentId":   agent_id,
        "timestamp": str(__import__("datetime").datetime.utcnow()),
    }, room=f"user_{conversation_id}")
