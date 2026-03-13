"""
Tests for Employee Onboarding Workflow.
Run with: pytest tests/test_onboarding.py -v
"""

import pytest
from unittest.mock import AsyncMock, patch


class TestOnboardingAgent:

    def test_get_onboarding_tasks_returns_10(self):
        """Onboarding should have exactly 10 default tasks."""
        from backend.app.agents.onboarding_agent import get_onboarding_tasks
        tasks = get_onboarding_tasks()
        assert len(tasks) == 10

    def test_onboarding_tasks_have_required_fields(self):
        """Each task must have order, task, and description."""
        from backend.app.agents.onboarding_agent import get_onboarding_tasks
        tasks = get_onboarding_tasks()
        for task in tasks:
            assert "order" in task
            assert "task" in task
            assert "description" in task
            assert isinstance(task["order"], int)
            assert len(task["task"]) > 0

    def test_onboarding_tasks_are_ordered(self):
        """Tasks should be in sequential order starting at 1."""
        from backend.app.agents.onboarding_agent import get_onboarding_tasks
        tasks = get_onboarding_tasks()
        orders = [t["order"] for t in tasks]
        assert orders == sorted(orders)
        assert orders[0] == 1

    @pytest.mark.asyncio
    async def test_guide_onboarding_returns_reply(self):
        """Onboarding guidance should return a reply dict."""
        from backend.app.agents.onboarding_agent import guide_onboarding

        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="Welcome! Please complete your tax form next.")]

        with patch("backend.app.agents.onboarding_agent.client") as mock_client:
            mock_client.messages.create.return_value = mock_response
            result = await guide_onboarding("What do I do next?", "Ananya Nair", ["Submit Government ID"])
            assert result["success"] is True
            assert len(result["reply"]) > 0


class TestOnboardingWorkflow:

    @pytest.mark.asyncio
    async def test_workflow_fails_without_required_fields(self):
        """Workflow must fail if employee data is missing required fields."""
        from workflows.onboarding_workflow import OnboardingWorkflow
        incomplete = {"first_name": "Test"}  # Missing last_name, email, department
        wf = OnboardingWorkflow(incomplete)

        with patch.object(wf, "_send_welcome_email", new=AsyncMock(return_value="skipped")):
            with patch.object(wf, "_notify_manager", new=AsyncMock(return_value="skipped")):
                result = await wf.run()
                # Validation step should have an error
                validation_step = next((s for s in result["steps"] if s["step"] == "_validate_employee_data"), None)
                assert validation_step is not None
                assert validation_step["status"] == "error"

    @pytest.mark.asyncio
    async def test_workflow_generates_employee_id(self):
        """Workflow should assign an EMP- prefixed ID."""
        from workflows.onboarding_workflow import OnboardingWorkflow
        employee = {
            "first_name": "Ananya", "last_name": "Nair",
            "email": "ananya@co.com", "department": "Marketing"
        }
        wf = OnboardingWorkflow(employee)

        with patch.object(wf, "_send_welcome_email", new=AsyncMock(return_value="skipped")):
            with patch.object(wf, "_notify_manager", new=AsyncMock(return_value="skipped")):
                await wf.run()
                assert wf.employee.get("employee_id", "").startswith("EMP-")

    @pytest.mark.asyncio
    async def test_workflow_status_is_completed(self):
        """Successful workflow should report completed status."""
        from workflows.onboarding_workflow import OnboardingWorkflow
        employee = {
            "first_name": "Test", "last_name": "User",
            "email": "test@co.com", "department": "Engineering"
        }
        wf = OnboardingWorkflow(employee)

        with patch.object(wf, "_send_welcome_email", new=AsyncMock(return_value="email sent")):
            with patch.object(wf, "_notify_manager", new=AsyncMock(return_value="notified")):
                result = await wf.run()
                assert result["status"] in ["completed", "completed_with_errors"]


# missing import fix
from unittest.mock import MagicMock
