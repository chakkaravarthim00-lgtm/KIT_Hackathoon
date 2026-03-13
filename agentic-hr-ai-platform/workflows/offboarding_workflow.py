"""
Offboarding Workflow — Manages employee exit process.
CRITICAL: Requires human-in-the-loop approval before execution.
"""

import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class OffboardingWorkflow:
    """
    Sensitive workflow: employee termination/resignation.
    Pauses at HUMAN_APPROVAL gate — no action taken without explicit approval.
    """

    def __init__(self, employee: dict, reason: str, last_day: str, approved_by: int = None):
        self.employee    = employee
        self.reason      = reason
        self.last_day    = last_day
        self.approved_by = approved_by
        self.status      = "pending_approval"
        self.steps       = []

    async def initiate(self) -> dict:
        """
        Phase 1: Prepare offboarding checklist and wait for human approval.
        Does NOT execute any irreversible actions.
        """
        checklist = self._build_checklist()
        self.status = "awaiting_hr_approval"
        logger.warning(f"⚠️ Offboarding initiated for {self.employee.get('email')} — AWAITING HUMAN APPROVAL")

        return {
            "status":    "awaiting_hr_approval",
            "message":   "Offboarding checklist prepared. HR Director approval required before proceeding.",
            "employee":  self.employee.get("email"),
            "last_day":  self.last_day,
            "reason":    self.reason,
            "checklist": checklist,
            "requires_human_approval": True,
        }

    async def execute(self, approver_id: int) -> dict:
        """
        Phase 2: Execute offboarding after human approves.
        Only call this after receiving explicit approval.
        """
        if not approver_id:
            raise PermissionError("Offboarding requires explicit human approver ID.")

        self.approved_by = approver_id
        self.status      = "executing"
        logger.warning(f"Offboarding APPROVED by {approver_id} — Executing for {self.employee.get('email')}")

        steps = [
            self._notify_it_revoke_access,
            self._process_final_payroll,
            self._send_exit_documentation,
            self._update_employee_status,
            self._notify_relevant_teams,
            self._archive_employee_data,
        ]

        for fn in steps:
            try:
                result = await fn()
                self.steps.append({"step": fn.__name__, "status": "ok", "result": result})
            except Exception as e:
                logger.error(f"Offboarding step {fn.__name__} failed: {e}")
                self.steps.append({"step": fn.__name__, "status": "error", "error": str(e)})

        self.status = "completed"
        return {
            "status":       "completed",
            "employee":     self.employee.get("email"),
            "approved_by":  approver_id,
            "steps":        self.steps,
            "completed_at": datetime.utcnow().isoformat(),
        }

    def _build_checklist(self) -> list:
        return [
            "Revoke all system and application access",
            "Process final payroll and any owed compensation",
            "Collect company equipment (laptop, phone, ID badge)",
            "Send exit documentation (termination letter, reference letter)",
            "Update employee status in HR system to TERMINATED",
            "Notify IT, Finance, and Security teams",
            "Schedule exit interview (optional)",
            "Archive employee records as per data retention policy",
        ]

    async def _notify_it_revoke_access(self) -> str:
        logger.info(f"Notifying IT to revoke access for {self.employee.get('email')}")
        return "IT notified to revoke email, VPN, Slack, and all system access."

    async def _process_final_payroll(self) -> str:
        logger.info("Processing final payroll.")
        return "Final payroll processed including leave encashment."

    async def _send_exit_documentation(self) -> str:
        logger.info("Sending exit documentation.")
        return "Exit letter and certificate of service sent to employee."

    async def _update_employee_status(self) -> str:
        logger.info("Updating employee status to TERMINATED.")
        return "Employee record updated: status=TERMINATED, is_active=False."

    async def _notify_relevant_teams(self) -> str:
        logger.info("Notifying HR, Finance, IT, and department manager.")
        return "All relevant teams notified of employee departure."

    async def _archive_employee_data(self) -> str:
        logger.info("Archiving employee records.")
        return "Employee data archived per 7-year retention policy."


async def run_offboarding(employee: dict, reason: str, last_day: str) -> dict:
    """Initiate offboarding workflow (Phase 1 — no destructive actions)."""
    wf = OffboardingWorkflow(employee, reason, last_day)
    return await wf.initiate()


async def approve_offboarding(employee: dict, reason: str, last_day: str, approver_id: int) -> dict:
    """Execute offboarding after human approval (Phase 2)."""
    wf = OffboardingWorkflow(employee, reason, last_day, approver_id)
    return await wf.execute(approver_id)
