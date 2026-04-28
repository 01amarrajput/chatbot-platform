import json
from datetime import datetime
from backend.config import settings
from backend.database import get_db, get_redis
from backend.socket_manager import sio

async def check_escalation(intent: str, session: dict) -> bool:
    if intent in ("escalate_to_agent", "speak_to_human"):
        return True
    if intent == "nlu_fallback" and session.get("fallbackCount", 0) >= settings.FALLBACK_LIMIT:
        return True
    return False

async def escalate(conversation_id: str, user_id: str) -> dict:
    try:
        db    = get_db()
        redis = await get_redis()
        conv  = await db.conversations.find_one({"_id": conversation_id})
        session_raw = await redis.get(f"session:{conversation_id}")
        session     = json.loads(session_raw or "{}")

        context = {
            "conversationId": conversation_id,
            "userId":         user_id,
            "messages":       conv.get("messages", []) if conv else [],
            "intents":        session.get("intents", []),
            "escalatedAt":    datetime.utcnow().isoformat(),
        }

        await sio.emit("new_escalation", {"conversationId": conversation_id, "context": context}, room="agent_room")
        await db.conversations.update_one(
            {"_id": conversation_id},
            {"$set": {"status": "escalated", "escalatedAt": datetime.utcnow()}}
        )
        await redis.setex(f"escalation:{conversation_id}", 3600, json.dumps(context, default=str))
        print(f"🆘 Escalated: {conversation_id}")
        return {"success": True}
    except Exception as e:
        print(f"❌ Escalation error: {e}")
        return {"success": False, "error": str(e)}
