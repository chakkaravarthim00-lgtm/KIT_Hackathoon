"""
Prompt utilities and shared prompt builders.
"""


def build_hr_context(employee: dict) -> str:
    return f"""
=== Employee Context ===
Name:                 {employee.get('full_name', 'Unknown')}
Employee ID:          {employee.get('employee_id', 'N/A')}
Department:           {employee.get('department', 'N/A')}
Job Title:            {employee.get('job_title', 'N/A')}
Annual Leave Balance: {employee.get('annual_leave_balance', 0):.1f} days
Sick Leave Balance:   {employee.get('sick_leave_balance', 0):.1f} days
Employment Status:    {employee.get('status', 'N/A')}
========================
"""


def build_policy_context(policies: dict) -> str:
    lines = ["=== HR Policies ==="]
    for name, content in policies.items():
        lines.append(f"\n[{name.upper()}]\n{content[:500]}...")
    lines.append("===================")
    return "\n".join(lines)


ESCALATION_TRIGGERS = [
    "termination", "terminate", "fire", "fired", "dismissal",
    "salary increase", "pay raise", "promotion",
    "discrimination", "harassment", "legal",
    "grievance", "complaint", "investigation",
    "medical certificate", "disability",
]


def requires_escalation(message: str) -> bool:
    """Check if a message contains sensitive topics needing human HR."""
    msg_lower = message.lower()
    return any(trigger in msg_lower for trigger in ESCALATION_TRIGGERS)


def format_leave_summary(leave_requests: list) -> str:
    if not leave_requests:
        return "No leave requests found."
    lines = ["📋 **Your Leave Requests:**\n"]
    for lr in leave_requests:
        status_emoji = {"approved": "✅", "pending": "⏳", "rejected": "❌", "cancelled": "🚫"}.get(lr.get("status", ""), "•")
        lines.append(
            f"{status_emoji} **{lr.get('leave_type', '').title()}** — "
            f"{lr.get('start_date', '')[:10]} to {lr.get('end_date', '')[:10]} "
            f"({lr.get('days_requested', 0):.0f} days) [{lr.get('status', '').upper()}]"
        )
    return "\n".join(lines)
