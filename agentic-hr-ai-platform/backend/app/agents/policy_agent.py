"""
Policy Agent - Answers HR policy questions using the knowledge base.
Retrieves and interprets HR policies for employees.
"""

import logging
import json
import os

from ai_layer.llm_engine import complete

logger = logging.getLogger(__name__)

# Load knowledge base at startup
_KNOWLEDGE_BASE: dict = {}
_POLICIES: dict = {}


def _load_knowledge_base():
    """Load HR FAQs and policies from data files."""
    global _KNOWLEDGE_BASE, _POLICIES

    faq_path = os.path.join(os.path.dirname(__file__), "../../../data/knowledge_base/hr_faqs.json")
    policy_path = os.path.join(os.path.dirname(__file__), "../../../data/hr_policies/leave_policy.txt")

    try:
        if os.path.exists(faq_path):
            with open(faq_path, "r") as f:
                _KNOWLEDGE_BASE = json.load(f)
    except Exception as e:
        logger.warning(f"Could not load FAQ knowledge base: {e}")

    try:
        if os.path.exists(policy_path):
            with open(policy_path, "r") as f:
                _POLICIES["leave"] = f.read()
    except Exception as e:
        logger.warning(f"Could not load leave policy: {e}")


_load_knowledge_base()

POLICY_PROMPT = """You are an HR Policy Expert AI assistant.

Your job is to answer employee questions about company HR policies accurately and clearly.

Available Policies:
- Leave Policy (annual, sick, maternity, paternity, emergency leave)
- Code of Conduct
- Remote Work Policy
- Benefits and Compensation
- Performance Review Process
- Health and Safety
- Anti-Harassment Policy
- IT and Data Security Policy

Guidelines:
- Always cite the relevant policy section when answering
- If the policy is unclear, acknowledge it and recommend speaking to HR
- Keep answers concise but complete
- Use simple, non-legal language

Built-in Knowledge Base:
{knowledge_base}

Leave Policy Document:
{leave_policy}
"""


async def answer_policy_query(question: str) -> dict:
    """
    Answer an HR policy question using the knowledge base and AI.
    """
    # Check FAQ cache first
    faq_answer = _search_faq(question)

    system = POLICY_PROMPT.format(
        knowledge_base=json.dumps(_KNOWLEDGE_BASE, indent=2)[:2000],
        leave_policy=_POLICIES.get("leave", "Not loaded")[:1000],
    )

    try:
        prompt = question
        if faq_answer:
            prompt = f"I found a relevant FAQ entry: {faq_answer}\n\nLet me provide a complete answer to: {question}"

        answer = complete(prompt=prompt, system=system)

        return {
            "success": True,
            "answer": answer,
            "from_faq": faq_answer is not None,
        }

    except Exception as e:
        logger.error(f"Policy agent error: {e}")
        return {
            "success": False,
            "answer": "I couldn't retrieve the policy information. Please contact HR directly.",
        }


def _search_faq(question: str) -> str | None:
    """Simple keyword search in FAQ knowledge base."""
    if not _KNOWLEDGE_BASE:
        return None

    question_lower = question.lower()
    faqs = _KNOWLEDGE_BASE.get("faqs", [])

    for faq in faqs:
        keywords = faq.get("keywords", [])
        if any(kw.lower() in question_lower for kw in keywords):
            return faq.get("answer")

    return None


def get_all_policies() -> list[str]:
    """Return list of all available HR policy topics."""
    return [
        "Annual Leave", "Sick Leave", "Maternity Leave", "Paternity Leave",
        "Emergency Leave", "Remote Work", "Code of Conduct", "Benefits",
        "Performance Reviews", "Anti-Harassment", "IT Security", "Health & Safety",
    ]
