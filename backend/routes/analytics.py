from fastapi import APIRouter, Depends, Query
from datetime import datetime, timedelta
from backend.database import get_db
from backend.middleware.auth import require_roles

router    = APIRouter()
is_staff  = require_roles(["admin", "agent"])

@router.get("/summary", dependencies=[Depends(is_staff)])
async def summary(days: int = Query(30, ge=1, le=365)):
    db    = get_db()
    since = datetime.utcnow() - timedelta(days=days)

    total       = await db.analyticsevents.count_documents({"timestamp": {"$gte": since}})
    resolved    = await db.analyticsevents.count_documents({"timestamp": {"$gte": since}, "resolved": True})
    escalations = await db.analyticsevents.count_documents({"timestamp": {"$gte": since}, "type": "escalation"})
    avg_pipe    = [{"$match": {"timestamp": {"$gte": since}}}, {"$group": {"_id": None, "avg": {"$avg": "$responseTime"}}}]
    avg_res     = await db.analyticsevents.aggregate(avg_pipe).to_list(1)
    avg_time    = round(avg_res[0]["avg"]) if avg_res else 0
    rate        = round(resolved / total * 100, 1) if total else 0

    return {"total": total, "resolved": resolved, "resolutionRate": rate, "avgResponseTime": avg_time, "escalations": escalations, "period": f"{days} days"}

@router.get("/intents", dependencies=[Depends(is_staff)])
async def intent_distribution(days: int = Query(7, ge=1, le=90)):
    db    = get_db()
    since = datetime.utcnow() - timedelta(days=days)
    pipe  = [
        {"$match": {"timestamp": {"$gte": since}, "intentName": {"$ne": "nlu_fallback"}}},
        {"$group": {"_id": "$intentName", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}, {"$limit": 10},
    ]
    dist = await db.analyticsevents.aggregate(pipe).to_list(10)
    return {"distribution": dist, "period": f"{days} days"}

@router.get("/volume", dependencies=[Depends(is_staff)])
async def daily_volume(days: int = Query(30, ge=1, le=90)):
    db    = get_db()
    since = datetime.utcnow() - timedelta(days=days)
    pipe  = [
        {"$match": {"timestamp": {"$gte": since}}},
        {"$group": {"_id": {"$dateToString": {"format": "%Y-%m-%d", "date": "$timestamp"}},
                    "count": {"$sum": 1}, "resolved": {"$sum": {"$cond": ["$resolved", 1, 0]}}}},
        {"$sort": {"_id": 1}},
    ]
    volume = await db.analyticsevents.aggregate(pipe).to_list(90)
    return {"volume": volume}
