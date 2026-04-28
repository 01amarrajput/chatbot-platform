import json, time
from fastapi import APIRouter
from backend.models.schemas import ChatRequest, ChatResponse
from backend.services.intent_classifier  import classify_intent
from backend.services.response_retriever import retrieve_response
from backend.services.escalation_service import check_escalation, escalate
from backend.services.conversation_logger import log_async
from backend.database import get_db, get_redis

router = APIRouter()

@router.post("/message", response_model=ChatResponse)
async def chat_message(body: ChatRequest):
    t0 = time.time()

    # 1. Classify intent
    result = await classify_intent(body.message)

    # 2. Session management (Redis)
    redis = await get_redis()
    key   = f"session:{body.conversationId}"
    session = json.loads(await redis.get(key) or "{}")

    if result.fallback:
        session["fallbackCount"] = session.get("fallbackCount", 0) + 1
    else:
        session["fallbackCount"] = 0
    session.setdefault("intents", []).append(result.intent)
    await redis.setex(key, 1800, json.dumps(session))

    # 3. Check escalation
    if await check_escalation(result.intent, session):
        await escalate(body.conversationId, body.userId or "anonymous")
        rt = int((time.time() - t0) * 1000)
        return ChatResponse(
            text="Connecting you with a live agent. Please hold on.",
            intent="escalation", confidence=1.0,
            responseTime=rt, escalated=True
        )

    # 4. Retrieve response
    ents_list = [{"entity": e.entity, "value": e.value} for e in result.entities]
    resp = await retrieve_response(result.intent, ents_list)
    rt   = int((time.time() - t0) * 1000)

    # 5. Log async (non-blocking)
    log_async(body.conversationId,
        {"text": body.message, "sender": "user", "intent": result.intent, "confidence": result.confidence},
        {"intent": result.intent, "confidence": result.confidence, "resolved": resp.success, "response_time": rt, "channel": body.channel}
    )

    from backend.models.schemas import EntityModel
    entities_out = [EntityModel(entity=e.entity, value=e.value, start=e.start, end=e.end) for e in result.entities]
    return ChatResponse(text=resp.text, intent=result.intent, confidence=result.confidence, entities=entities_out, responseTime=rt)

@router.get("/conversations/{conversation_id}")
async def get_conversation(conversation_id: str):
    db   = get_db()
    conv = await db.conversations.find_one({"_id": conversation_id})
    if not conv:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Conversation not found")
    conv["_id"] = str(conv["_id"])
    return conv

@router.post("/conversations/end")
async def end_conversation(body: dict):
    from datetime import datetime
    db = get_db()
    await db.conversations.update_one(
        {"_id": body.get("conversationId")},
        {"$set": {"status": "resolved", "endTime": datetime.utcnow()}}
    )
    return {"success": True}
