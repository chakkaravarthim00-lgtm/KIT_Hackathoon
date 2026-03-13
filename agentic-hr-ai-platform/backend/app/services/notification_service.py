"""
Notification Service - Manages in-app and push notifications.
"""

import logging
from datetime import datetime
from typing import Optional

logger = logging.getLogger(__name__)

# In-memory notification store (replace with Redis or DB in production)
_notifications: dict[int, list] = {}


def create_notification(
    employee_id: int,
    title: str,
    message: str,
    notification_type: str = "info",
    link: Optional[str] = None,
) -> dict:
    """Create a new notification for an employee."""
    notif = {
        "id": len(_notifications.get(employee_id, [])) + 1,
        "employee_id": employee_id,
        "title": title,
        "message": message,
        "type": notification_type,  # info | success | warning | error
        "link": link,
        "is_read": False,
        "created_at": datetime.utcnow().isoformat(),
    }
    _notifications.setdefault(employee_id, []).append(notif)
    logger.info(f"Notification created for employee {employee_id}: {title}")
    return notif


def get_notifications(employee_id: int, unread_only: bool = False) -> list:
    """Get notifications for an employee."""
    notifs = _notifications.get(employee_id, [])
    if unread_only:
        notifs = [n for n in notifs if not n["is_read"]]
    return sorted(notifs, key=lambda x: x["created_at"], reverse=True)


def mark_read(employee_id: int, notification_id: int) -> bool:
    """Mark a notification as read."""
    notifs = _notifications.get(employee_id, [])
    for n in notifs:
        if n["id"] == notification_id:
            n["is_read"] = True
            return True
    return False


def mark_all_read(employee_id: int):
    """Mark all notifications as read."""
    for n in _notifications.get(employee_id, []):
        n["is_read"] = True


# Convenience notification creators
def notify_leave_submitted(employee_id: int, request_id: str):
    create_notification(
        employee_id, "Leave Request Submitted",
        f"Your leave request {request_id} has been submitted and is pending approval.",
        "info", f"/leave/{request_id}"
    )


def notify_leave_approved(employee_id: int, request_id: str):
    create_notification(
        employee_id, "✅ Leave Approved",
        f"Your leave request {request_id} has been approved.",
        "success", f"/leave/{request_id}"
    )


def notify_leave_rejected(employee_id: int, request_id: str, reason: str = None):
    create_notification(
        employee_id, "❌ Leave Rejected",
        f"Your leave request {request_id} was rejected. {reason or ''}",
        "error", f"/leave/{request_id}"
    )


def notify_onboarding_task(employee_id: int, task_name: str):
    create_notification(
        employee_id, "New Onboarding Task",
        f"Please complete: {task_name}",
        "warning", "/onboarding"
    )
