import asyncio
import httpx
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from backend.config import settings

TIMEOUT    = 5.0
MAX_RETRY  = 3

@dataclass
class Entity:
    entity:     str
    value:      str
    start:      int   = 0
    end:        int   = 0
    confidence: float = 1.0

@dataclass
class ClassificationResult:
    intent:     str
    confidence: float
    entities:   List[Entity] = field(default_factory=list)
    fallback:   bool = False
    error:      Optional[str] = None

async def classify_intent(message: str, retry: int = 0) -> ClassificationResult:
    """Call Rasa NLU HTTP API and classify user message intent."""
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT) as client:
            resp = await client.post(
                f"{settings.RASA_SERVER_URL}/model/parse",
                json={"text": message}
            )
            resp.raise_for_status()
            data = resp.json()

        intent   = data.get("intent", {})
        raw_ents = data.get("entities", [])

        if intent.get("confidence", 0) < settings.CONFIDENCE_THRESHOLD:
            return ClassificationResult(intent="nlu_fallback", confidence=intent.get("confidence", 0), fallback=True)

        entities = [
            Entity(entity=e["entity"], value=str(e["value"]),
                   start=e.get("start",0), end=e.get("end",0),
                   confidence=e.get("confidence_entity",1.0))
            for e in raw_ents
        ]
        return ClassificationResult(
            intent=intent["name"], confidence=intent["confidence"],
            entities=entities, fallback=False
        )

    except (httpx.TimeoutException, httpx.ConnectError) as e:
        if retry < MAX_RETRY:
            await asyncio.sleep(0.2 * (2 ** retry))
            return await classify_intent(message, retry + 1)
        return ClassificationResult(intent="nlu_fallback", confidence=0.0, fallback=True, error=str(e))
    except Exception as e:
        return ClassificationResult(intent="nlu_fallback", confidence=0.0, fallback=True, error=str(e))
