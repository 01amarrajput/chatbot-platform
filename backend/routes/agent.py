from fastapi import APIRouter, Depends
from datetime import datetime
from bson import ObjectId
from backend.database import get_db
from backend.middleware.auth import require_roles

router   = APIRouter()
is_agent = require_roles(["agent", "admin"])

@router.get("/conversations/active", dependencies=[Depends(is_agent)])
async def active_conversations():
    db    = get_db()
    convs = await db.conversations.find({"status": "escalated"}).sort("escalatedAt", -1).to_list(50)
    for c in convs:
        c["_id"] = str(c["_id"])
    return {"conversations": convs, "total": len(convs)}

@router.post("/conversations/{conversation_id}/resolve", dependencies=[Depends(is_agent)])
async def resolve_conversation(conversation_id: str):
    db = get_db()
    await db.conversations.update_one(
        {"_id": conversation_id},
        {"$set": {"status": "resolved", "endTime": datetime.utcnow()}}
    )
    return {"success": True}
