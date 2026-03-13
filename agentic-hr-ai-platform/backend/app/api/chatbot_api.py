"""
Chatbot API - Main conversational interface for the HR AI platform.
Routes messages to appropriate agents based on intent.
"""

from fastapi import APIRouter, HTTPException
from app.database.schema import ChatRequest, ChatResponse
from app.agents.hr_agent import hr_agent_respond
from app.agents.leave_agent import check_leave_balance, get_leave_policy
from app.agents.policy_agent import answer_policy_query
import logging
import uuid

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/message", response_model=ChatResponse)
async def chat_message(request: ChatRequest):
    """
    Process an employee message and return an AI response.
    The HR Agent detects intent and routes to specialized agents.
    """
    session_id = request.session_id or str(uuid.uuid4())

    # Build employee context (in prod, load from DB)
    employee_context = {
        "id": request.employee_id,
        "name": "Employee",
        "annual_leave_balance": 14.0,
        "sick_leave_balance": 8.0,
    }

    # Route through main HR agent
    agent_result = await hr_agent_respond(
        message=request.message,
        employee_id=request.employee_id,
        history=[m.model_dump() for m in (request.history or [])],
    )

    intent = agent_result.get("intent", "general_faq")
    reply = agent_result.get("reply", "")

    # Specialized routing based on detected intent
    if intent == "leave_balance":
        reply = await check_leave_balance(employee_context)

    elif intent == "policy_query":
        policy_result = await answer_policy_query(request.message)
        reply = policy_result.get("answer", reply)

    return ChatResponse(
        session_id=session_id,
        reply=reply,
        intent=intent,
        action=agent_result.get("extracted_data"),
    )


@router.post("/session", tags=["Chatbot"])
async def create_session():
    """Create a new chat session."""
    return {"session_id": str(uuid.uuid4())}


@router.get("/intents", tags=["Chatbot"])
async def get_supported_intents():
    """Return list of supported HR chatbot intents."""
    return {
        "intents": [
            {"id": "leave_request",  "description": "Apply for leave"},
            {"id": "leave_balance",  "description": "Check leave balance"},
            {"id": "policy_query",   "description": "Ask about HR policies"},
            {"id": "onboarding",     "description": "Onboarding assistance"},
            {"id": "general_faq",    "description": "General HR questions"},
            {"id": "escalate",       "description": "Escalate to human HR"},
        ]
    }
