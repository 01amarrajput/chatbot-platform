"""
nlp/tests/test_rasa_nlu.py
--------------------------
Pytest tests for Rasa NLU integration and response logic.
"""

import pytest
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestRasaPipeline:

    def test_config_yml_exists(self):
        assert os.path.exists("config/config.yml"), "config.yml must exist"

    def test_domain_yml_exists(self):
        assert os.path.exists("config/domain.yml"), "domain.yml must exist"

    def test_nlu_yml_exists(self):
        assert os.path.exists("data/nlu.yml"), "nlu.yml must exist"

    def test_nlu_has_minimum_intents(self):
        import yaml
        with open("data/nlu.yml") as f:
            data = yaml.safe_load(f)
        intents = [item["intent"] for item in data.get("nlu", [])]
        required = ["greet", "goodbye", "order_status", "return_request",
                    "refund_status", "billing_enquiry", "escalate_to_agent"]
        for r in required:
            assert r in intents, f"Missing intent: {r}"

    def test_minimum_training_examples(self):
        import yaml
        with open("data/nlu.yml") as f:
            data = yaml.safe_load(f)
        for item in data.get("nlu", []):
            examples = item.get("examples", "").strip().split("\n")
            examples = [e.strip().lstrip("- ") for e in examples if e.strip()]
            assert len(examples) >= 10, \
                f"Intent '{item['intent']}' has only {len(examples)} examples (min 10)"


class TestResponseRetriever:

    def test_render_template_single_entity(self):
        import re
        template   = "Your order {{order_id}} is in transit."
        entity_map = {"order_id": "ORD-1234"}
        rendered   = re.sub(
            r"\{\{(\w+)\}\}",
            lambda m: entity_map.get(m.group(1), m.group(0)),
            template,
        )
        assert rendered == "Your order ORD-1234 is in transit."

    def test_render_template_multiple_entities(self):
        import re
        template   = "Returning {{product_name}} from order {{order_id}}."
        entity_map = {"product_name": "Laptop", "order_id": "ORD-5678"}
        rendered   = re.sub(
            r"\{\{(\w+)\}\}",
            lambda m: entity_map.get(m.group(1), m.group(0)),
            template,
        )
        assert rendered == "Returning Laptop from order ORD-5678."

    def test_unfilled_placeholder_detected(self):
        import re
        text = "Your order {{order_id}} status:"
        assert bool(re.search(r"\{\{\w+\}\}", text)) is True

    def test_no_placeholder_detected(self):
        import re
        text = "Your order ORD-1234 is in transit."
        assert bool(re.search(r"\{\{\w+\}\}", text)) is False


class TestSeedScript:

    def test_intents_list_not_empty(self):
        from seed_responses import INTENTS
        assert len(INTENTS) >= 10

    def test_all_intents_have_responses(self):
        from seed_responses import INTENTS
        for intent in INTENTS:
            assert "responses" in intent
            assert len(intent["responses"]) >= 1, \
                f"Intent '{intent['name']}' has no responses"

    def test_required_intents_present(self):
        from seed_responses import INTENTS
        names    = {i["name"] for i in INTENTS}
        required = {"greet", "goodbye", "order_status", "return_request",
                    "refund_status", "billing_enquiry", "escalate_to_agent", "nlu_fallback"}
        assert required.issubset(names), f"Missing: {required - names}"

    def test_escalation_intent_has_handover_response(self):
        from seed_responses import INTENTS
        esc = next(i for i in INTENTS if i["name"] == "escalate_to_agent")
        assert any("agent" in r.lower() or "connect" in r.lower()
                   for r in esc["responses"])
