"""models/user.py"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from enum import Enum


class RoleEnum(str, Enum):
    user  = "user"
    agent = "agent"
    admin = "admin"


class UserCreate(BaseModel):
    name:     str
    email:    EmailStr
    password: str
    role:     RoleEnum = RoleEnum.user


class UserLogin(BaseModel):
    email:    EmailStr
    password: str


class UserResponse(BaseModel):
    id:    str
    name:  str
    email: str
    role:  str


class Token(BaseModel):
    access_token: str
    token_type:   str = "bearer"
    user:         UserResponse
