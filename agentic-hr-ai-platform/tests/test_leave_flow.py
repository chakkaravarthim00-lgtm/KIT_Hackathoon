"""
Tests for Leave Management Workflow.
Run with: pytest tests/test_leave_flow.py -v
"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, patch, MagicMock


class TestLeaveAgent:

    def test_calculate_working_days_weekend_excluded(self):
        """Working days calculation should skip Sat/Sun."""
        from backend.app.agents.leave_agent import calculate_working_days
        # Mon Mar 10 to Fri Mar 14 = 5 working days
        start = datetime(2025, 3, 10)
        end   = datetime(2025, 3, 14)
        assert calculate_working_days(start, end) == 5.0

    def test_calculate_working_days_includes_start_and_end(self):
        """Single day leave should return 1.0."""
        from backend.app.agents.leave_agent import calculate_working_days
        day = datetime(2025, 3, 13)  # Thursday
        assert calculate_working_days(day, day) == 1.0

    def test_calculate_working_days_weekend_only(self):
        """Sat–Sun only range should return 0 working days."""
        from backend.app.agents.leave_agent import calculate_working_days
        sat = datetime(2025, 3, 15)
        sun = datetime(2025, 3, 16)
        assert calculate_working_days(sat, sun) == 0.0

    @pytest.mark.asyncio
    async def test_check_leave_balance_format(self):
        """Leave balance response should mention both leave types."""
        from backend.app.agents.leave_agent import check_leave_balance
        employee = {"name": "Priya Sharma", "annual_leave_balance": 14.0, "sick_leave_balance": 8.0}
        result = await check_leave_balance(employee)
        assert "14" in result
        assert "8" in result
        assert "Annual" in result or "annual" in result.lower()

    def test_extract_leave_data_valid(self):
        """Should correctly parse leave data block."""
        from backend.app.agents.leave_agent import _extract_leave_data
        import json
        data = {"leave_type": "annual", "start_date": "2025-03-20", "end_date": "2025-03-22", "days_count": 3, "is_valid": True, "policy_issues": [], "response": "Leave request looks good!"}
        text = f"<leave_data>{json.dumps(data)}</leave_data>"
        result = _extract_leave_data(text)
        assert result["leave_type"] == "annual"
        assert result["days_count"] == 3
        assert result["is_valid"] is True

    def test_extract_leave_data_fallback(self):
        """Malformed block should return response fallback."""
        from backend.app.agents.leave_agent import _extract_leave_data
        result = _extract_leave_data("Sorry, I could not parse the dates.")
        assert "response" in result


class TestLeaveWorkflow:

    @pytest.mark.asyncio
    async def test_leave_workflow_validates_date_range(self):
        """Workflow should fail if end date is before start date."""
        from workflows.leave_workflow import LeaveWorkflow
        leave = {
            "start_date": datetime(2025, 3, 20).isoformat(),
            "end_date":   datetime(2025, 3, 18).isoformat(),
            "leave_type": "annual",
            "days_requested": 3,
        }
        employee = {"email": "test@co.com", "annual_leave_balance": 14}
        wf = LeaveWorkflow(leave, employee)
        result = await wf.run()
        assert result["success"] is False
        assert any("date" in e.lower() for e in result["errors"])

    @pytest.mark.asyncio
    async def test_leave_workflow_balance_check_fails(self):
        """Workflow should fail if insufficient leave balance."""
        from workflows.leave_workflow import LeaveWorkflow
        future_start = (datetime.utcnow() + timedelta(days=5)).isoformat()
        future_end   = (datetime.utcnow() + timedelta(days=10)).isoformat()
        leave = {
            "start_date":     future_start,
            "end_date":       future_end,
            "leave_type":     "annual",
            "days_requested": 50,  # Way more than balance
        }
        employee = {"email": "test@co.com", "annual_leave_balance": 5}
        wf = LeaveWorkflow(leave, employee)
        result = await wf.run()
        assert result["success"] is False
        assert any("balance" in e.lower() for e in result["errors"])
