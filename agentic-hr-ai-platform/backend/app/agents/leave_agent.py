"""
Leave Agent - Handles all leave-related workflows.
Checks balances, validates policy, processes requests.
"""

import logging
from datetime import datetime, timedelta
from typing import Optional

from ai_layer.llm_engine import complete

logger = logging.getLogger(__name__)

LEAVE_SYSTEM_PROMPT = """You are an HR Leave Management specialist AI agent.

Your responsibilities:
- Parse leave requests from natural language
- Check if leave is valid based on company policy
- Extract leave dates, type, and reason from conversations
- Explain leave policy clearly

Leave Policy Rules:
- Annual Leave: 21 days/year, requires 2-day advance notice
- Sick Leave: 10 days/year, can be same-day
- Maternity Leave: 90 days paid
- Paternity Leave: 10 days paid
- Emergency Leave: Up to 3 days, manager approval required
- Leave cannot be carried over beyond 5 days per year

When extracting leave requests, provide structured data:
<leave_data>
{
  "leave_type": "annual|sick|maternity|paternity|emergency|unpaid",
  "start_date": "YYYY-MM-DD",
  "end_date": "YYYY-MM-DD",
  "days_count": 0,
  "reason": "optional reason",
  "is_valid": true,
  "policy_issues": [],
  "response": "Your response to the employee"
}
</leave_data>
"""


async def process_leave_request(message: str, employee_context: dict) -> dict:
    """
    Process a leave request from natural language.
    Returns structured leave request data and response.
    """
    context_info = f"""
Employee Context:
- Name: {employee_context.get('name', 'Employee')}
- Annual Leave Balance: {employee_context.get('annual_leave_balance', 0)} days
- Sick Leave Balance: {employee_context.get('sick_leave_balance', 0)} days
- Today's Date: {datetime.now().strftime('%Y-%m-%d')}
"""

    try:
        prompt = f"{context_info}\n\nEmployee request: {message}"
        raw_text = complete(prompt=prompt, system=LEAVE_SYSTEM_PROMPT)
        leave_data = _extract_leave_data(raw_text)

        return {
            "success": True,
            "leave_data": leave_data,
            "reply": leave_data.get("response", raw_text),
        }

    except Exception as e:
        logger.error(f"Leave agent error: {e}")
        return {
            "success": False,
            "reply": "Unable to process leave request. Please try again.",
            "leave_data": {},
        }


async def check_leave_balance(employee: dict) -> str:
    """Return formatted leave balance for employee."""
    return (
        f"📊 **Leave Balance for {employee.get('name', 'you')}:**\n\n"
        f"• Annual Leave: **{employee.get('annual_leave_balance', 0):.1f} days** remaining\n"
        f"• Sick Leave: **{employee.get('sick_leave_balance', 0):.1f} days** remaining\n\n"
        f"_Balances reset on January 1st each year._"
    )


async def get_leave_policy(leave_type: Optional[str] = None) -> str:
    """Retrieve leave policy information using AI."""
    query = f"Explain the {leave_type} leave policy" if leave_type else "Summarize all leave policies"
    system_prompt = "You are an HR policy expert. Answer concisely and clearly based on standard HR leave policies."

    return complete(prompt=query, system=system_prompt)


def _extract_leave_data(text: str) -> dict:
    """Extract structured leave data from <leave_data> block."""
    import json
    try:
        start = text.find("<leave_data>")
        end = text.find("</leave_data>")
        if start != -1 and end != -1:
            json_str = text[start + 12:end].strip()
            return json.loads(json_str)
    except Exception as e:
        logger.warning(f"Failed to parse leave data: {e}")
    return {"response": text}


def calculate_working_days(start_date: datetime, end_date: datetime) -> float:
    """Calculate number of working days (Mon-Fri) between two dates."""
    days = 0
    current = start_date
    while current <= end_date:
        if current.weekday() < 5:  # Monday = 0, Friday = 4
            days += 1
        current += timedelta(days=1)
    return float(days)
