"""
tests/test_chat.py — Pytest tests for chat API endpoints.
"""

import pytest
from httpx import AsyncClient
from unittest.mock import AsyncMock, patch, MagicMock
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture
def mock_classify_high():
    from services.intent_classifier import ClassificationResult, Entity
    return ClassificationResult(
        intent="order_status", confidence=0.92,
        entities=[Entity(entity="order_id", value="ORD-1234")],
        fallback=False,
    )


@pytest.fixture
def mock_classify_fallback():
    from services.intent_classifier import ClassificationResult
    return ClassificationResult(
        intent="nlu_fallback", confidence=0.30, fallback=True,
    )


@pytest.mark.asyncio
async def test_classify_high_confidence(mock_classify_high):
    assert mock_classify_high.intent == "order_status"
    assert mock_classify_high.confidence == 0.92
    assert mock_classify_high.fallback is False
    assert len(mock_classify_high.entities) == 1
    assert mock_classify_high.entities[0].entity == "order_id"


@pytest.mark.asyncio
async def test_classify_fallback(mock_classify_fallback):
    assert mock_classify_fallback.intent == "nlu_fallback"
    assert mock_classify_fallback.fallback is True


@pytest.mark.asyncio
async def test_response_retriever_fallback():
    from services.response_retriever import retrieve_response
    with patch("services.response_retriever.get_db") as mock_db:
        mock_col = AsyncMock()
        mock_col.find_one = AsyncMock(return_value=None)
        mock_db.return_value.__getitem__.return_value = mock_col
        result = await retrieve_response("nlu_fallback", [])
    assert result.success is False
    assert result.intent  == "nlu_fallback"
    assert len(result.text) > 0


@pytest.mark.asyncio
async def test_response_retriever_entity_substitution():
    from services.response_retriever import _render, _has_placeholders
    template = "Your order {{order_id}} is in transit."
    rendered = _render(template, {"order_id": "ORD-9876"})
    assert rendered == "Your order ORD-9876 is in transit."
    assert _has_placeholders(rendered) is False


@pytest.mark.asyncio
async def test_missing_entity_triggers_clarification():
    from services.response_retriever import retrieve_response
    with patch("services.response_retriever.get_db") as mock_db:
        mock_col = AsyncMock()
        mock_col.find_one = AsyncMock(return_value={
            "name": "order_status", "active": True,
            "responses": ["I'll check order {{order_id}} for you."],
        })
        mock_db.return_value.__getitem__.return_value = mock_col
        result = await retrieve_response("order_status", [])
    assert result.clarification is True


@pytest.mark.asyncio
async def test_escalation_trigger():
    from services.escalation_service import should_escalate
    result = await should_escalate("escalate_to_agent", {})
    assert result is True


@pytest.mark.asyncio
async def test_escalation_after_fallback_threshold():
    from services.escalation_service import should_escalate
    session = {"fallback_count": 3}
    result  = await should_escalate("nlu_fallback", session)
    assert result is True


@pytest.mark.asyncio
async def test_no_escalation_normal_intent():
    from services.escalation_service import should_escalate
    result = await should_escalate("greet", {"fallback_count": 0})
    assert result is False


def test_password_hashing():
    from middleware.auth import hash_password, verify_password
    pwd    = "SecurePass123!"
    hashed = hash_password(pwd)
    assert hashed != pwd
    assert verify_password(pwd, hashed) is True
    assert verify_password("WrongPass", hashed) is False


def test_jwt_token_creation_and_decode():
    from middleware.auth import create_access_token, decode_token
    data  = {"sub": "user123", "role": "admin"}
    token = create_access_token(data)
    assert isinstance(token, str)
    decoded = decode_token(token)
    assert decoded["sub"]  == "user123"
    assert decoded["role"] == "admin"
