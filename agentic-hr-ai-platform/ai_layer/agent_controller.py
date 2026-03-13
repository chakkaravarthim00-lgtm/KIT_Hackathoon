"""
Agent Controller - Top-level orchestrator that routes requests to sub-agents.
Acts as the AI brain of the HR platform.
"""

import logging
from typing import Optional
from ai_layer.llm_engine import classify_intent

logger = logging.getLogger(__name__)


class AgentController:
    """
    Routes incoming HR requests to the correct specialist agent.
    Supports: HR Agent, Leave Agent, Policy Agent, Onboarding Agent.
    """

    AGENT_MAP = {
        "leave_request":   "leave_agent",
        "leave_balance":   "leave_agent",
        "leave_status":    "leave_agent",
        "policy_query":    "policy_agent",
        "onboarding_help": "onboarding_agent",
        "document_upload": "onboarding_agent",
        "general_faq":     "hr_agent",
        "escalate_to_human": "escalation",
    }

    def __init__(self):
        self.request_log: list[dict] = []

    async def handle(self, message: str, employee_id: Optional[int], history: list) -> dict:
        """
        Main entry point. Classifies intent, routes to agent, returns response.
        """
        # Step 1: Classify intent
        intent_result = classify_intent(message)
        intent = intent_result.get("intent", "general_faq")
        confidence = intent_result.get("confidence", 0.5)

        logger.info(f"Intent: {intent} (confidence: {confidence:.2f}) | Employee: {employee_id}")

        # Step 2: Route to correct agent
        agent_name = self.AGENT_MAP.get(intent, "hr_agent")

        # Step 3: Execute agent
        response = await self._dispatch(agent_name, intent, message, employee_id, history)

        # Step 4: Log request
        self.request_log.append({
            "intent": intent,
            "agent": agent_name,
            "employee_id": employee_id,
            "message_preview": message[:80],
        })

        return {
            "intent": intent,
            "confidence": confidence,
            "agent": agent_name,
            **response,
        }

    async def _dispatch(self, agent_name: str, intent: str, message: str, employee_id: Optional[int], history: list) -> dict:
        """Dispatch to the appropriate agent module."""

        if agent_name == "escalation":
            return {
                "reply": (
                    "This request requires attention from a human HR representative. "
                    "I've flagged your query and an HR team member will reach out within 24 hours. "
                    "For urgent matters, please contact hr@company.com directly."
                ),
                "requires_human": True,
            }

        if agent_name == "leave_agent":
            from backend.app.agents.leave_agent import process_leave_request, check_leave_balance
            if intent == "leave_balance":
                reply = await check_leave_balance({"name": "Employee", "annual_leave_balance": 14, "sick_leave_balance": 8})
                return {"reply": reply}
            else:
                result = await process_leave_request(message, {"name": "Employee", "annual_leave_balance": 14})
                return result

        if agent_name == "policy_agent":
            from backend.app.agents.policy_agent import answer_policy_query
            result = await answer_policy_query(message)
            return result

        if agent_name == "onboarding_agent":
            from backend.app.agents.onboarding_agent import guide_onboarding
            result = await guide_onboarding(message, "Employee", [])
            return result

        # Default: HR Agent
        from backend.app.agents.hr_agent import hr_agent_respond
        result = await hr_agent_respond(message, employee_id, history)
        return result


# Singleton controller
controller = AgentController()
