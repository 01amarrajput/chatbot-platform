"""models/intent.py"""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class IntentCreate(BaseModel):
    name:            str
    trainingPhrases: List[str] = []
    responses:       List[str]
    priority:        int = 1


class IntentUpdate(BaseModel):
    trainingPhrases: Optional[List[str]] = None
    responses:       Optional[List[str]] = None
    priority:        Optional[int]       = None
    active:          Optional[bool]      = None


class IntentResponse(BaseModel):
    id:              str
    name:            str
    trainingPhrases: List[str]
    responses:       List[str]
    priority:        int
    active:          bool
    activeVersion:   str
    lastUpdated:     datetime
