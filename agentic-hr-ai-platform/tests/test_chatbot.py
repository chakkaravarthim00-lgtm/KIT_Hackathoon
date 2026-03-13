"""
Tests for the AI HR Chatbot API.
Run with: pytest tests/test_chatbot.py -v
"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock


# ── Unit Tests: HR Agent ──────────────────────────────────────
class TestHRAgent:

    def test_extract_action_valid_json(self):
        """Test JSON extraction from action block."""
        from backend.app.agents.hr_agent import _extract_action
        text = """
        Some text before.
        <action>
        {"intent": "leave_balance", "confidence": 0.95, "extracted_data": {}, "requires_human": false, "response": "Your balance is 14 days."}
        </action>
        """
        result = _extract_action(text)
        assert result["intent"] == "leave_balance"
        assert result["confidence"] == 0.95
        assert result["requires_human"] is False

    def test_extract_action_missing_block(self):
        """Test graceful handling of missing action block."""
        from backend.app.agents.hr_agent import _extract_action
        result = _extract_action("Just a plain text response with no action block.")
        assert result == {}

    def test_extract_action_invalid_json(self):
        """Test graceful handling of malformed JSON."""
        from backend.app.agents.hr_agent import _extract_action
        result = _extract_action("<action>{invalid json here}</action>")
        assert result == {}


# ── Unit Tests: Chatbot API ───────────────────────────────────
class TestChatbotAPI:

    @pytest.mark.asyncio
    async def test_chat_message_returns_session_id(self):
        """Chat response must include a session_id."""
        from backend.app.api.chatbot_api import chat_message
        from backend.app.database.schema import ChatRequest

        mock_agent_result = {
            "reply": "Your annual leave balance is 14 days.",
            "intent": "leave_balance",
            "confidence": 0.92,
            "extracted_data": {},
            "requires_human": False,
        }

        with patch("backend.app.api.chatbot_api.hr_agent_respond", new=AsyncMock(return_value=mock_agent_result)):
            with patch("backend.app.api.chatbot_api.check_leave_balance", new=AsyncMock(return_value="Balance: 14 days")):
                request = ChatRequest(
                    session_id="test-session-123",
                    message="What is my leave balance?",
                    employee_id=1,
                    history=[],
                )
                response = await chat_message(request)
                assert response.session_id == "test-session-123"
                assert response.intent == "leave_balance"

    @pytest.mark.asyncio
    async def test_chat_message_no_session_id_generates_one(self):
        """If no session_id is provided, one should be generated."""
        from backend.app.api.chatbot_api import chat_message
        from backend.app.database.schema import ChatRequest

        mock_result = {"reply": "Hello!", "intent": "general_faq", "confidence": 0.8, "extracted_data": {}, "requires_human": False}

        with patch("backend.app.api.chatbot_api.hr_agent_respond", new=AsyncMock(return_value=mock_result)):
            request = ChatRequest(session_id="auto-gen", message="Hello", history=[])
            response = await chat_message(request)
            assert response.session_id is not None
            assert len(response.session_id) > 0

    def test_get_supported_intents(self):
        """Intents endpoint should return a non-empty list."""
        import asyncio
        from backend.app.api.chatbot_api import get_supported_intents
        result = asyncio.run(get_supported_intents())
        assert "intents" in result
        assert len(result["intents"]) > 0


# ── Integration Tests ─────────────────────────────────────────
class TestChatbotIntegration:

    @pytest.mark.asyncio
    async def test_escalation_intent_sets_requires_human(self):
        """Sensitive topics should trigger escalation."""
        from backend.app.utils.prompts import requires_escalation
        assert requires_escalation("I want to discuss my termination") is True
        assert requires_escalation("Apply annual leave for Monday")    is False
        assert requires_escalation("I have a harassment complaint")    is True
        assert requires_escalation("What is the maternity policy?")    is False
