"""
Workflow Service - Orchestrates multi-step HR workflows.
Coordinates agents, database updates, and notifications.
"""

import logging
from datetime import datetime
from typing import Optional

from app.config import settings

logger = logging.getLogger(__name__)


class WorkflowEngine:
    """
    Central workflow orchestrator.
    Manages multi-step HR processes with state tracking.
    """

    def __init__(self):
        self.workflows: dict = {}

    async def start_workflow(self, workflow_type: str, context: dict) -> dict:
        """Start a new HR workflow."""
        import uuid
        workflow_id = f"WF-{str(uuid.uuid4().int)[:8]}"

        workflow = {
            "id": workflow_id,
            "type": workflow_type,
            "status": "started",
            "context": context,
            "steps": [],
            "started_at": datetime.utcnow().isoformat(),
        }

        self.workflows[workflow_id] = workflow
        logger.info(f"Workflow started: {workflow_id} ({workflow_type})")

        # Execute steps based on type
        if workflow_type == "onboarding":
            await self._run_onboarding_workflow(workflow_id, context)
        elif workflow_type == "leave_request":
            await self._run_leave_workflow(workflow_id, context)
        elif workflow_type == "offboarding":
            await self._run_offboarding_workflow(workflow_id, context)

        return workflow

    async def _run_onboarding_workflow(self, workflow_id: str, context: dict):
        """Execute onboarding workflow steps."""
        steps = [
            "validate_employee_data",
            "create_employee_record",
            "generate_employee_id",
            "create_onboarding_tasks",
            "setup_it_accounts",         # Would call IT system API
            "send_welcome_email",
            "notify_manager",
            "schedule_orientation",
        ]
        await self._execute_steps(workflow_id, steps, context)

    async def _run_leave_workflow(self, workflow_id: str, context: dict):
        """Execute leave request workflow steps."""
        steps = [
            "validate_leave_request",
            "check_leave_balance",
            "apply_policy_rules",
            "create_leave_record",
            "notify_manager_for_approval",
            "update_hr_calendar",         # Would integrate with calendar system
        ]
        await self._execute_steps(workflow_id, steps, context)

    async def _run_offboarding_workflow(self, workflow_id: str, context: dict):
        """Execute offboarding workflow steps — requires human approval gate."""
        steps = [
            "initiate_offboarding_checklist",
            "HUMAN_APPROVAL_REQUIRED",    # Hard stop — human must approve
            "revoke_system_access",
            "process_final_payroll",
            "send_exit_documentation",
            "update_employee_status",
        ]
        await self._execute_steps(workflow_id, steps, context)

    async def _execute_steps(self, workflow_id: str, steps: list, context: dict):
        """Execute each step, handling human approval gates."""
        wf = self.workflows[workflow_id]

        for step in steps:
            if step == "HUMAN_APPROVAL_REQUIRED":
                wf["steps"].append({"step": step, "status": "waiting_human_approval"})
                wf["status"] = "waiting_human_approval"
                logger.info(f"Workflow {workflow_id} paused — awaiting human approval.")
                return  # Pause until human acts

            wf["steps"].append({"step": step, "status": "completed", "completed_at": datetime.utcnow().isoformat()})
            logger.debug(f"Workflow {workflow_id} step '{step}' completed.")

        wf["status"] = "completed"
        wf["completed_at"] = datetime.utcnow().isoformat()
        logger.info(f"Workflow {workflow_id} completed successfully.")

    def get_workflow(self, workflow_id: str) -> Optional[dict]:
        return self.workflows.get(workflow_id)

    def approve_workflow(self, workflow_id: str, approver_id: int) -> bool:
        """Human approves a paused workflow and resumes it."""
        wf = self.workflows.get(workflow_id)
        if not wf or wf["status"] != "waiting_human_approval":
            return False
        wf["approved_by"] = approver_id
        wf["approved_at"] = datetime.utcnow().isoformat()
        wf["status"] = "completed"
        logger.info(f"Workflow {workflow_id} approved by {approver_id}.")
        return True


# Singleton workflow engine instance
workflow_engine = WorkflowEngine()
