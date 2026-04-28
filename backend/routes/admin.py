from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime
from bson import ObjectId
from backend.database import get_db
from backend.middleware.auth import require_roles
from backend.models.schemas import IntentCreate, IntentUpdate

router   = APIRouter()
is_admin = require_roles(["admin"])

@router.get("/intents", dependencies=[Depends(is_admin)])
async def list_intents():
    db      = get_db()
    intents = await db.intents.find({"active": True}).sort("name", 1).to_list(200)
    for i in intents:
        i["_id"] = str(i["_id"])
    return {"intents": intents, "total": len(intents)}

@router.post("/intents", status_code=201, dependencies=[Depends(is_admin)])
async def create_intent(body: IntentCreate):
    db = get_db()
    if await db.intents.find_one({"name": body.name}):
        raise HTTPException(status_code=409, detail="Intent already exists")
    doc = body.model_dump()
    doc.update({"active": True, "activeVersion": "1.0", "lastUpdated": datetime.utcnow()})
    result = await db.intents.insert_one(doc)
    return {"success": True, "id": str(result.inserted_id)}

@router.put("/intents/{intent_id}", dependencies=[Depends(is_admin)])
async def update_intent(intent_id: str, body: IntentUpdate):
    db      = get_db()
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    updates["lastUpdated"] = datetime.utcnow()
    result  = await db.intents.update_one({"_id": ObjectId(intent_id)}, {"$set": updates})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Intent not found")
    return {"success": True}

@router.delete("/intents/{intent_id}", dependencies=[Depends(is_admin)])
async def delete_intent(intent_id: str):
    db = get_db()
    await db.intents.update_one({"_id": ObjectId(intent_id)}, {"$set": {"active": False}})
    return {"success": True}

@router.post("/model/retrain", dependencies=[Depends(is_admin)])
async def retrain_model():
    print("🔄 NLP model retraining triggered")
    return {"success": True, "message": "Model retraining started. This may take a few minutes."}
