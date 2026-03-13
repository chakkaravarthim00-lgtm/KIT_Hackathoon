"""
Onboarding Agent - Guides new employees through the onboarding process.
Manages tasks, document collection, and welcome flows.
"""

import logging
from typing import Optional

from ai_layer.llm_engine import complete

logger = logging.getLogger(__name__)

ONBOARDING_PROMPT = """You are a friendly HR Onboarding Coordinator AI.

Your job is to:
- Guide new employees through their onboarding journey
- Help them understand what documents to submit
- Answer questions about their first day, benefits, and policies
- Track their onboarding task completion

Standard Onboarding Tasks:
1. Submit government-issued ID and proof of address
2. Complete tax forms (W-4 or equivalent)
3. Sign employment contract
4. Set up company email and IT accounts
5. Complete compliance and security training
6. Meet with manager for orientation
7. Review employee handbook
8. Enroll in benefits (health insurance, retirement)
9. Set up direct deposit / payroll
10. Complete mandatory HR training modules

Be warm, welcoming, and helpful. New employees may be nervous — reassure them!
"""

DEFAULT_ONBOARDING_TASKS = [
    {"order": 1, "task": "Submit government-issued ID",          "description": "Upload a copy of your passport or national ID card."},
    {"order": 2, "task": "Submit proof of address",              "description": "Utility bill or bank statement (within 3 months)."},
    {"order": 3, "task": "Complete tax registration form",       "description": "Fill out your tax/withholding form in the employee portal."},
    {"order": 4, "task": "Sign employment contract",             "description": "Review and e-sign your offer letter and employment agreement."},
    {"order": 5, "task": "Set up company email",                 "description": "IT will send credentials. Set up 2FA immediately."},
    {"order": 6, "task": "Complete security awareness training", "description": "Mandatory 30-min online module. Must be done within 48h."},
    {"order": 7, "task": "Review employee handbook",             "description": "Read and acknowledge the employee handbook policies."},
    {"order": 8, "task": "Enroll in health benefits",            "description": "Select your health, dental, and vision plan within 30 days."},
    {"order": 9, "task": "Set up payroll / direct deposit",      "description": "Add your bank account details in the payroll portal."},
    {"order": 10, "task": "Schedule manager orientation",         "description": "Book a 1:1 with your manager in your first week."},
]


async def guide_onboarding(message: str, employee_name: str, completed_tasks: list[str]) -> dict:
    """
    Guide an employee through onboarding with conversational AI.
    """
    context = f"""
New Employee: {employee_name}
Completed Tasks: {', '.join(completed_tasks) if completed_tasks else 'None yet'}
Pending Tasks: {', '.join([t['task'] for t in DEFAULT_ONBOARDING_TASKS if t['task'] not in completed_tasks])}

Employee message: {message}
"""
    try:
        reply = complete(prompt=context, system=ONBOARDING_PROMPT)
        return {
            "success": True,
            "reply": reply,
        }
    except Exception as e:
        logger.error(f"Onboarding agent error: {e}")
        return {
            "success": False,
            "reply": "I'm having trouble right now. Please contact HR directly for onboarding help.",
        }


def get_onboarding_tasks() -> list[dict]:
    """Return the list of default onboarding tasks."""
    return DEFAULT_ONBOARDING_TASKS


async def generate_welcome_message(employee_name: str, department: str, manager_name: Optional[str]) -> str:
    """Generate personalized welcome message for a new employee."""
    prompt = (
        f"Write a warm, professional welcome message for {employee_name} who is joining the {department} department. "
        f"Their manager is {manager_name or 'to be confirmed'}. "
        "Keep it friendly, concise (3-4 sentences), and encouraging."
    )
    system_prompt = "You are an HR coordinator writing welcome messages for new employees."
    return complete(prompt=prompt, system=system_prompt)
