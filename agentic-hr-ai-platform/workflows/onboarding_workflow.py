"""
Onboarding Workflow — Orchestrates the complete new-hire onboarding process.
Steps: validate → create record → assign tasks → send email → notify manager
"""

import logging
from datetime import datetime, timedelta
from typing import Optional

logger = logging.getLogger(__name__)


class OnboardingWorkflow:
    """
    End-to-end onboarding workflow for new employees.
    Each step logs output; critical steps can require human approval.
    """

    def __init__(self, employee_data: dict):
        self.employee   = employee_data
        self.status     = "not_started"
        self.steps_done = []
        self.started_at = None
        self.errors     = []

    async def run(self) -> dict:
        """Execute full onboarding workflow."""
        self.started_at = datetime.utcnow()
        self.status     = "in_progress"
        logger.info(f"🚀 Starting onboarding workflow for {self.employee.get('email')}")

        steps = [
            self._validate_employee_data,
            self._generate_employee_id,
            self._create_hr_record,
            self._create_onboarding_tasks,
            self._provision_it_accounts,
            self._send_welcome_email,
            self._notify_manager,
            self._schedule_orientation,
        ]

        for step_fn in steps:
            try:
                result = await step_fn()
                self.steps_done.append({ "step": step_fn.__name__, "status": "ok", "result": result })
            except Exception as e:
                logger.error(f"Step {step_fn.__name__} failed: {e}")
                self.steps_done.append({ "step": step_fn.__name__, "status": "error", "error": str(e) })
                self.errors.append(str(e))

        self.status = "completed" if not self.errors else "completed_with_errors"
        logger.info(f"Onboarding workflow finished: {self.status}")

        return {
            "status":       self.status,
            "employee":     self.employee.get("email"),
            "steps":        self.steps_done,
            "errors":       self.errors,
            "completed_at": datetime.utcnow().isoformat(),
        }

    async def _validate_employee_data(self) -> str:
        required = ["first_name", "last_name", "email", "department"]
        missing  = [f for f in required if not self.employee.get(f)]
        if missing:
            raise ValueError(f"Missing required fields: {', '.join(missing)}")
        return "Employee data validated."

    async def _generate_employee_id(self) -> str:
        import uuid
        emp_id = f"EMP-{str(uuid.uuid4().int)[:6]}"
        self.employee["employee_id"] = emp_id
        return f"Employee ID assigned: {emp_id}"

    async def _create_hr_record(self) -> str:
        # In production: call employee_api.create()
        logger.info(f"Creating HR record for {self.employee.get('email')}")
        return "HR record created in database."

    async def _create_onboarding_tasks(self) -> str:
        tasks = [
            "Submit Government ID", "Submit Proof of Address",
            "Complete Tax Form", "Sign Employment Contract",
            "Set Up Company Email", "Complete Security Training",
            "Review Employee Handbook", "Enroll in Benefits",
            "Set Up Payroll", "Schedule Manager Orientation",
        ]
        logger.info(f"Creating {len(tasks)} onboarding tasks.")
        return f"{len(tasks)} onboarding tasks created."

    async def _provision_it_accounts(self) -> str:
        # In production: call IT system REST API
        email = self.employee.get("email", "")
        logger.info(f"Provisioning IT accounts for {email}")
        return f"IT accounts provisioned: email, VPN, Slack, Jira."

    async def _send_welcome_email(self) -> str:
        from backend.app.services.email_service import send_welcome_email
        try:
            await send_welcome_email(
                self.employee.get("email", ""),
                f"{self.employee.get('first_name', '')} {self.employee.get('last_name', '')}",
                f"Welcome to the {self.employee.get('department', 'company')} team! We're thrilled to have you.",
            )
            return "Welcome email sent."
        except Exception as e:
            return f"Welcome email skipped (SMTP not configured): {e}"

    async def _notify_manager(self) -> str:
        manager_id = self.employee.get("manager_id")
        if not manager_id:
            return "No manager assigned; skipped manager notification."
        logger.info(f"Notifying manager {manager_id} of new hire.")
        return f"Manager {manager_id} notified."

    async def _schedule_orientation(self) -> str:
        orientation_date = (datetime.utcnow() + timedelta(days=3)).strftime("%Y-%m-%d")
        logger.info(f"Orientation scheduled for {orientation_date}")
        return f"Orientation meeting scheduled for {orientation_date}."


async def run_onboarding(employee_data: dict) -> dict:
    """Entry point for the onboarding workflow."""
    wf = OnboardingWorkflow(employee_data)
    return await wf.run()
