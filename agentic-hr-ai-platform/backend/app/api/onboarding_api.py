"""
Onboarding API - Manages new employee onboarding workflows.
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from datetime import datetime, timedelta
import logging

from app.database.db import get_db
from app.database.models import Employee, OnboardingTask
from app.agents.onboarding_agent import get_onboarding_tasks, generate_welcome_message
from app.services.email_service import send_welcome_email

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/{employee_id}/start", status_code=201)
async def start_onboarding(employee_id: int, db: AsyncSession = Depends(get_db)):
    """
    Kick off the onboarding workflow for a new employee.
    Creates all default onboarding tasks and sends welcome email.
    """
    result = await db.execute(select(Employee).where(Employee.id == employee_id))
    emp = result.scalar_one_or_none()
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found.")

    # Create onboarding tasks
    tasks_data = get_onboarding_tasks()
    tasks_created = []
    for t in tasks_data:
        task = OnboardingTask(
            employee_id=emp.id,
            task_name=t["task"],
            description=t["description"],
            order_index=t["order"],
            due_date=datetime.utcnow() + timedelta(days=7),
        )
        db.add(task)
        tasks_created.append(task)

    await db.flush()

    # Send welcome email
    try:
        welcome_msg = await generate_welcome_message(
            employee_name=emp.full_name,
            department=emp.department or "your department",
            manager_name=None,
        )
        await send_welcome_email(emp.email, emp.full_name, welcome_msg)
    except Exception as e:
        logger.warning(f"Welcome email failed: {e}")

    return {
        "message": f"Onboarding started for {emp.full_name}",
        "employee_id": emp.employee_id,
        "tasks_created": len(tasks_created),
    }


@router.get("/{employee_id}/tasks")
async def get_onboarding_progress(employee_id: int, db: AsyncSession = Depends(get_db)):
    """Get onboarding task list and completion status for an employee."""
    result = await db.execute(
        select(OnboardingTask)
        .where(OnboardingTask.employee_id == employee_id)
        .order_by(OnboardingTask.order_index)
    )
    tasks = result.scalars().all()

    total = len(tasks)
    completed = sum(1 for t in tasks if t.is_completed)
    progress_pct = round((completed / total) * 100) if total > 0 else 0

    return {
        "total_tasks": total,
        "completed_tasks": completed,
        "progress_percentage": progress_pct,
        "tasks": [
            {
                "id": t.id,
                "task_name": t.task_name,
                "description": t.description,
                "is_completed": t.is_completed,
                "completed_at": t.completed_at,
                "due_date": t.due_date,
                "order_index": t.order_index,
            }
            for t in tasks
        ],
    }


@router.patch("/{employee_id}/tasks/{task_id}/complete", status_code=200)
async def complete_onboarding_task(
    employee_id: int,
    task_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Mark an onboarding task as completed."""
    result = await db.execute(
        select(OnboardingTask).where(
            OnboardingTask.id == task_id,
            OnboardingTask.employee_id == employee_id,
        )
    )
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")

    task.is_completed = True
    task.completed_at = datetime.utcnow()
    await db.flush()
    return {"message": f"Task '{task.task_name}' marked as complete."}
