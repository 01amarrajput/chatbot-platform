from fastapi import APIRouter, HTTPException
from passlib.context import CryptContext
from backend.database import get_db
from backend.middleware.auth import create_access_token
from backend.models.schemas import LoginRequest, TokenResponse

router = APIRouter()
pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")

@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest):
    db   = get_db()
    user = await db.users.find_one({"email": body.email})
    if not user or not pwd_ctx.verify(body.password, user.get("password", "")):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token({"sub": str(user["_id"]), "role": user.get("role", "user"), "email": user["email"]})
    return TokenResponse(access_token=token, role=user.get("role", "user"))

@router.post("/register")
async def register(body: LoginRequest):
    db = get_db()
    if await db.users.find_one({"email": body.email}):
        raise HTTPException(status_code=409, detail="Email already registered")
    hashed = pwd_ctx.hash(body.password)
    result = await db.users.insert_one({"email": body.email, "password": hashed, "role": "user"})
    return {"success": True, "id": str(result.inserted_id)}
