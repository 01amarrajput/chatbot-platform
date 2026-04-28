from motor.motor_asyncio import AsyncIOMotorClient
import redis.asyncio as aioredis
from backend.config import settings

_mongo_client = None
_redis_client = None
db = None

async def connect_db():
    global _mongo_client, db, _redis_client
    _mongo_client = AsyncIOMotorClient(settings.MONGODB_URI)
    db = _mongo_client.get_default_database()
    _redis_client = await aioredis.from_url(settings.REDIS_URL, decode_responses=True)
    print("✅ DB & Redis connected")

async def disconnect_db():
    if _mongo_client:
        _mongo_client.close()
    if _redis_client:
        await _redis_client.close()

def get_db():
    return db

async def get_redis():
    return _redis_client
