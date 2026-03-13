"""
HR Agent - Main Orchestrator Agent
Routes employee requests to specialized sub-agents.
Uses Gemini API for NLP and intent detection.
"""

import json
import logging
from typing import Optional

from ai_layer.llm_engine import complete

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an intelligent HR virtual assistant for a company's HR platform.

Your role is to:
1. Understand employee requests related to HR topics
2. Identify the intent and extract key information
3. Respond helpfully and professionally
4. Take appropriate actions (leave requests, policy lookups, onboarding guidance)

HR Capabilities:
- Leave management (check balance, apply leave, view history)
- HR policy queries (maternity, sick leave, code of conduct, etc.)
- Employee onboarding assistance
- General HR FAQ

IMPORTANT RULES:
- Always be polite, professional, and empathetic
- For sensitive actions (payroll changes, termination), escalate to human HR
- If you cannot handle a request, escalate gracefully
- Extract structured data from natural language

When responding, always include a JSON block in your response using this format:
<action>
{
  "intent": "leave_request|leave_balance|policy_query|onboarding|general_faq|escalate",
  "confidence": 0.0-1.0,
  "extracted_data": {},
  "requires_human": false,
  "response": "Your natural language response to the employee"
}
</action>
"""


async def hr_agent_respond(
    message: str,
    employee_id: Optional[int],
    history: list[dict]
) -> dict:
    """
    Main HR agent that processes employee messages.
    Returns structured response with intent, action, and reply.
    """
    messages = []

    # Add conversation history
    for msg in history[-10:]:  # Last 10 messages for context
        messages.append({
            "role": msg["role"],
            "content": msg["content"]
        })

    # Add current message
    messages.append({"role": "user", "content": message})

    try:
        # Convert history to Gemini format
        gemini_history = []
        for msg in history[-10:]:  # Last 10 messages for context
            role = "user" if msg["role"] == "user" else "model"
            gemini_history.append({"role": role, "parts": [msg["content"]]})

        raw_text = complete(
            prompt=message,
            system=SYSTEM_PROMPT,
            history=gemini_history
        )

        # Parse action block
        action_data = _extract_action(raw_text)

        return {
            "reply": action_data.get("response", raw_text),
            "intent": action_data.get("intent", "general_faq"),
            "confidence": action_data.get("confidence", 0.5),
            "extracted_data": action_data.get("extracted_data", {}),
            "requires_human": action_data.get("requires_human", False),
            "raw": raw_text,
        }

    except Exception as e:
        logger.error(f"HR Agent error: {e}")
        return {
            "reply": "I'm sorry, I'm having trouble processing your request. Please try again or contact HR directly.",
            "intent": "error",
            "confidence": 0.0,
            "extracted_data": {},
            "requires_human": True,
        }


def _extract_action(text: str) -> dict:
    """Extract structured JSON from <action> block in AI response."""
    try:
        start = text.find("<action>")
        end = text.find("</action>")
        if start != -1 and end != -1:
            json_str = text[start + 8:end].strip()
            return json.loads(json_str)
    except json.JSONDecodeError as e:
        logger.warning(f"Failed to parse action JSON: {e}")
    return {}
