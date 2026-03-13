"""
Leave Workflow — End-to-end leave request processing.
Steps: validate → check balance → policy check → record → notify → calendar
"""

import logging
from datetime import datetime
from typing import Optional

logger = logging.getLogger(__name__)


class LeaveWorkflow:
    """
    Orchestrates a leave request from submission to final record update.
    """

    def __init__(self, leave_data: dict, employee: dict):
        self.leave    = leave_data
        self.employee = employee
        self.steps    = []
        self.approved = False
        self.errors   = []

    async def run(self) -> dict:
        logger.info(f"🏖️ Starting leave workflow for {self.employee.get('email')}")

        pipeline = [
            self._validate_request,
            self._check_leave_balance,
            self._apply_policy_rules,
            self._create_leave_record,
            self._send_manager_notification,
            self._update_hr_calendar,
        ]

        for fn in pipeline:
            try:
                result = await fn()
                self.steps.append({"step": fn.__name__, "status": "ok", "result": result})
                if result == "STOP":
                    break
            except Exception as e:
                logger.error(f"Leave workflow step {fn.__name__} failed: {e}")
                self.steps.append({"step": fn.__name__, "status": "error", "error": str(e)})
                self.errors.append(str(e))
                break

        return {
            "success":    not self.errors,
            "steps":      self.steps,
            "errors":     self.errors,
            "request_id": self.leave.get("request_id", "N/A"),
        }

    async def _validate_request(self) -> str:
        if not self.leave.get("start_date") or not self.leave.get("end_date"):
            raise ValueError("Start date and end date are required.")
        start = datetime.fromisoformat(str(self.leave["start_date"]))
        end   = datetime.fromisoformat(str(self.leave["end_date"]))
        if end < start:
            raise ValueError("End date must be after start date.")
        return "Leave request validated."

    async def _check_leave_balance(self) -> str:
        leave_type = self.leave.get("leave_type", "")
        days       = self.leave.get("days_requested", 0)

        if leave_type == "annual":
            balance = self.employee.get("annual_leave_balance", 0)
            if balance < days:
                raise ValueError(f"Insufficient annual leave balance ({balance:.1f} days remaining, {days} requested).")
        elif leave_type == "sick":
            balance = self.employee.get("sick_leave_balance", 0)
            if balance < days:
                raise ValueError(f"Insufficient sick leave balance ({balance:.1f} days remaining).")

        return f"Leave balance sufficient ({days} days requested)."

    async def _apply_policy_rules(self) -> str:
        leave_type  = self.leave.get("leave_type", "")
        start       = datetime.fromisoformat(str(self.leave["start_date"]))
        notice_days = (start - datetime.utcnow()).days

        if leave_type == "annual" and notice_days < 2:
            raise ValueError("Annual leave requires at least 2 working days' advance notice.")
        return "Policy rules satisfied."

    async def _create_leave_record(self) -> str:
        logger.info(f"Creating leave record: {self.leave.get('request_id')}")
        return "Leave record created in database."

    async def _send_manager_notification(self) -> str:
        logger.info("Sending leave approval request to manager.")
        return "Manager notified for approval."

    async def _update_hr_calendar(self) -> str:
        # In production: call Google Calendar or Outlook API
        logger.info("Updating HR shared calendar.")
        return "HR calendar updated (pending approval)."


async def run_leave_workflow(leave_data: dict, employee: dict) -> dict:
    """Entry point for the leave workflow."""
    wf = LeaveWorkflow(leave_data, employee)
    return await wf.run()
