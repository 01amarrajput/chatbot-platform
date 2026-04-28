import asyncio
from datetime import datetime
from typing import Dict
from backend.database import get_db

def log_async(conversation_id: str, message_data: Dict, analytics_data: Dict):
    """Fire-and-forget async logger — never blocks response pipeline."""
    asyncio.create_task(_log(conversation_id, message_data, analytics_data))

async def _log(conversation_id: str, message_data: Dict, analytics_data: Dict):
    import time
    start = time.time()
    try:
        db = get_db()
        message_data["timestamp"] = datetime.utcnow()
        await db.conversations.update_one(
            {"_id": conversation_id},
            {"$push": {"messages": message_data}, "$setOnInsert": {"startTime": datetime.utcnow(), "status": "active"}},
            upsert=True,
        )
        await db.analyticsevents.insert_one({
            "conversationId": conversation_id,
            "type":           analytics_data.get("type", "message"),
            "intentName":     analytics_data.get("intent"),
            "confidence":     analytics_data.get("confidence"),
            "resolved":       analytics_data.get("resolved", False),
            "responseTime":   analytics_data.get("response_time"),
            "channel":        analytics_data.get("channel", "web"),
            "timestamp":      datetime.utcnow(),
        })
        elapsed = (time.time() - start) * 1000
        if elapsed > 100:
            print(f"⚠️  Slow log: {elapsed:.0f}ms")
    except Exception as e:
        print(f"❌ Log error: {e}")
