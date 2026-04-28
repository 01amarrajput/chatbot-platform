import re, random, chevron
from dataclasses import dataclass
from typing import List, Dict
from backend.database import get_db

FALLBACKS = [
    "I'm sorry, I didn't quite understand that. Could you rephrase?",
    "I'm not sure I understood. Could you provide more details?",
    "Could you try asking in a different way?",
]

CLARIFICATIONS = {
    "order_status":   "Could you please share your order ID so I can check the status?",
    "return_request": "Please provide your order ID and the item you'd like to return.",
    "track_shipment": "Please share your shipment tracking number or order ID.",
    "refund_status":  "Could you share the order ID for this refund enquiry?",
}

@dataclass
class RetrievalResult:
    text:          str
    intent:        str
    success:       bool
    clarification: bool = False

async def retrieve_response(intent_name: str, entities: List[Dict]) -> RetrievalResult:
    if intent_name == "nlu_fallback":
        return RetrievalResult(text=random.choice(FALLBACKS), intent=intent_name, success=False)

    entity_map = {e["entity"]: str(e["value"]) for e in entities}

    db  = get_db()
    doc = await db.intents.find_one({"name": intent_name, "active": True})

    if not doc or not doc.get("responses"):
        return RetrievalResult(text=random.choice(FALLBACKS), intent=intent_name, success=False)

    template = random.choice(doc["responses"])
    rendered = chevron.render(template, entity_map)

    if re.search(r"\{\{\w+\}\}", rendered):
        clarification = CLARIFICATIONS.get(intent_name, "Could you provide more details?")
        return RetrievalResult(text=clarification, intent=intent_name, success=True, clarification=True)

    return RetrievalResult(text=rendered, intent=intent_name, success=True)
