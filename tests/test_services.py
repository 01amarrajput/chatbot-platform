"""
Pytest test suite for Python backend services.
Run: pytest tests/ -v
"""
import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

# ── Intent Classifier ─────────────────────────────────────────
class TestIntentClassifier:

    @pytest.mark.asyncio
    async def test_high_confidence_returns_intent(self):
        mock_data = {"intent":{"name":"order_status","confidence":0.92},"entities":[{"entity":"order_id","value":"ORD-1234","start":20,"end":28,"confidence_entity":0.98}],"intent_ranking":[]}
        with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mp:
            mp.return_value.json.return_value = mock_data
            mp.return_value.raise_for_status   = MagicMock()
            from backend.services.intent_classifier import classify_intent
            result = await classify_intent("Where is my order ORD-1234?")
        assert result.intent     == "order_status"
        assert result.confidence == 0.92
        assert result.fallback   is False
        assert result.entities[0].entity == "order_id"
        assert result.entities[0].value  == "ORD-1234"

    @pytest.mark.asyncio
    async def test_low_confidence_triggers_fallback(self):
        mock_data = {"intent":{"name":"order_status","confidence":0.20},"entities":[],"intent_ranking":[]}
        with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mp:
            mp.return_value.json.return_value = mock_data
            mp.return_value.raise_for_status   = MagicMock()
            from backend.services.intent_classifier import classify_intent
            result = await classify_intent("some unclear message")
        assert result.intent  == "nlu_fallback"
        assert result.fallback is True

    @pytest.mark.asyncio
    async def test_connection_error_returns_fallback(self):
        import httpx
        with patch("httpx.AsyncClient.post", side_effect=httpx.ConnectError("refused")):
            from backend.services.intent_classifier import classify_intent
            result = await classify_intent("hello")
        assert result.intent   == "nlu_fallback"
        assert result.fallback is True
        assert result.error    is not None

    @pytest.mark.asyncio
    async def test_entity_extraction(self):
        mock_data = {"intent":{"name":"return_request","confidence":0.88},"entities":[{"entity":"product_name","value":"laptop","start":22,"end":28,"confidence_entity":0.95},{"entity":"order_id","value":"ORD-555","start":40,"end":47,"confidence_entity":0.91}],"intent_ranking":[]}
        with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mp:
            mp.return_value.json.return_value = mock_data
            mp.return_value.raise_for_status   = MagicMock()
            from backend.services.intent_classifier import classify_intent
            result = await classify_intent("I want to return my laptop order ORD-555")
        assert len(result.entities) == 2
        entities_map = {e.entity: e.value for e in result.entities}
        assert entities_map["product_name"] == "laptop"
        assert entities_map["order_id"]     == "ORD-555"

# ── Response Retriever ────────────────────────────────────────
class TestResponseRetriever:

    def test_template_render_with_entity(self):
        import re, chevron
        template = "Your order {{order_id}} is in transit."
        rendered = chevron.render(template, {"order_id": "ORD-5678"})
        assert rendered == "Your order ORD-5678 is in transit."

    def test_template_multiple_entities(self):
        import chevron
        template = "Returning {{product_name}} for order {{order_id}}."
        rendered = chevron.render(template, {"product_name": "Laptop", "order_id": "ORD-9999"})
        assert rendered == "Returning Laptop for order ORD-9999."

    @pytest.mark.asyncio
    async def test_fallback_intent(self):
        from backend.services.response_retriever import retrieve_response
        result = await retrieve_response("nlu_fallback", [])
        assert result.success is False
        assert len(result.text) > 0

    @pytest.mark.asyncio
    async def test_missing_entity_triggers_clarification(self):
        mock_doc = {"name":"order_status","active":True,"responses":["I will check order {{order_id}} for you."]}
        with patch("backend.services.response_retriever.get_db") as mock_db:
            mock_col = AsyncMock()
            mock_col.find_one = AsyncMock(return_value=mock_doc)
            mock_db.return_value.intents = mock_col
            from backend.services.response_retriever import retrieve_response
            result = await retrieve_response("order_status", [])
        assert result.clarification is True

    @pytest.mark.asyncio
    async def test_unknown_intent_fallback(self):
        with patch("backend.services.response_retriever.get_db") as mock_db:
            mock_col = AsyncMock()
            mock_col.find_one = AsyncMock(return_value=None)
            mock_db.return_value.intents = mock_col
            from backend.services.response_retriever import retrieve_response
            result = await retrieve_response("unknown_xyz", [])
        assert result.success is False

# ── Escalation Service ────────────────────────────────────────
class TestEscalationService:

    @pytest.mark.asyncio
    async def test_explicit_escalation_intent(self):
        from backend.services.escalation_service import check_escalation
        assert await check_escalation("escalate_to_agent", {}) is True

    @pytest.mark.asyncio
    async def test_speak_to_human_intent(self):
        from backend.services.escalation_service import check_escalation
        assert await check_escalation("speak_to_human", {}) is True

    @pytest.mark.asyncio
    async def test_fallback_limit_triggers_escalation(self):
        from backend.services.escalation_service import check_escalation
        assert await check_escalation("nlu_fallback", {"fallbackCount": 3}) is True

    @pytest.mark.asyncio
    async def test_below_fallback_limit_no_escalation(self):
        from backend.services.escalation_service import check_escalation
        assert await check_escalation("nlu_fallback", {"fallbackCount": 1}) is False

    @pytest.mark.asyncio
    async def test_normal_intent_no_escalation(self):
        from backend.services.escalation_service import check_escalation
        assert await check_escalation("greet", {"fallbackCount": 0}) is False

# ── Auth Middleware ───────────────────────────────────────────
class TestAuthMiddleware:

    def test_create_and_decode_token(self):
        from backend.middleware.auth import create_access_token, decode_token
        token   = create_access_token({"sub": "user123", "role": "admin", "email": "test@test.com"})
        payload = decode_token(token)
        assert payload["sub"]   == "user123"
        assert payload["role"]  == "admin"
        assert payload["email"] == "test@test.com"

    def test_invalid_token_raises(self):
        from backend.middleware.auth import decode_token
        from fastapi import HTTPException
        with pytest.raises(HTTPException) as exc:
            decode_token("invalid.token.here")
        assert exc.value.status_code == 401

# ── Seed Script ───────────────────────────────────────────────
class TestSeedScript:

    def test_all_required_intents_present(self):
        from nlp.seed_responses import INTENTS
        names    = [i["name"] for i in INTENTS]
        required = ["greet","goodbye","order_status","return_request","refund_status","billing_enquiry","escalate_to_agent","nlu_fallback"]
        for r in required:
            assert r in names, f"Missing: {r}"

    def test_each_intent_has_responses(self):
        from nlp.seed_responses import INTENTS
        for intent in INTENTS:
            assert len(intent["responses"]) >= 1, f"{intent['name']} has no responses"
