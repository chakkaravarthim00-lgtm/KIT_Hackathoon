"""
Leave Management API
Handles leave requests, approvals, and balance queries.
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from datetime import datetime
import uuid
import logging

from app.database.db import get_db
from app.database.models import Employee, LeaveRequest, LeaveStatus
from app.database.schema import LeaveRequestCreate, LeaveRequestResponse, LeaveApprovalRequest
from app.agents.leave_agent import calculate_working_days
from app.services.email_service import send_leave_notification

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/request", response_model=LeaveRequestResponse, status_code=201)
async def create_leave_request(
    payload: LeaveRequestCreate,
    db: AsyncSession = Depends(get_db),
):
    """Submit a new leave request."""
    # Validate employee exists
    emp_result = await db.execute(
        select(Employee).where(Employee.id == payload.employee_id)
    )
    emp = emp_result.scalar_one_or_none()
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found.")

    # Calculate days
    days = calculate_working_days(payload.start_date, payload.end_date)
    if days <= 0:
        raise HTTPException(status_code=400, detail="Invalid date range.")

    # Check balance for annual leave
    if payload.leave_type.value == "annual" and emp.annual_leave_balance < days:
        raise HTTPException(
            status_code=400,
            detail=f"Insufficient annual leave balance. Available: {emp.annual_leave_balance:.1f} days, Requested: {days:.1f} days."
        )

    leave = LeaveRequest(
        request_id=f"LVR-{str(uuid.uuid4().int)[:8]}",
        employee_id=payload.employee_id,
        leave_type=payload.leave_type,
        start_date=payload.start_date,
        end_date=payload.end_date,
        days_requested=days,
        reason=payload.reason,
        status=LeaveStatus.PENDING,
    )
    db.add(leave)
    await db.flush()
    await db.refresh(leave)

    # Send notification to manager (non-blocking)
    try:
        await send_leave_notification(emp, leave)
    except Exception as e:
        logger.warning(f"Failed to send leave notification: {e}")

    logger.info(f"Leave request created: {leave.request_id}")
    return leave


@router.get("/employee/{employee_id}", response_model=List[LeaveRequestResponse])
async def get_employee_leaves(employee_id: int, db: AsyncSession = Depends(get_db)):
    """Get all leave requests for an employee."""
    result = await db.execute(
        select(LeaveRequest)
        .where(LeaveRequest.employee_id == employee_id)
        .order_by(LeaveRequest.created_at.desc())
    )
    return result.scalars().all()


@router.get("/pending", response_model=List[LeaveRequestResponse])
async def get_pending_leaves(db: AsyncSession = Depends(get_db)):
    """Get all pending leave requests (for HR/manager view)."""
    result = await db.execute(
        select(LeaveRequest).where(LeaveRequest.status == LeaveStatus.PENDING)
    )
    return result.scalars().all()


@router.patch("/{request_id}/approve", response_model=LeaveRequestResponse)
async def approve_or_reject_leave(
    request_id: str,
    payload: LeaveApprovalRequest,
    db: AsyncSession = Depends(get_db),
):
    """Approve or reject a leave request (Human-in-the-loop)."""
    result = await db.execute(
        select(LeaveRequest).where(LeaveRequest.request_id == request_id)
    )
    leave = result.scalar_one_or_none()
    if not leave:
        raise HTTPException(status_code=404, detail="Leave request not found.")

    if leave.status != LeaveStatus.PENDING:
        raise HTTPException(status_code=400, detail=f"Leave is already {leave.status}.")

    if payload.approved:
        leave.status = LeaveStatus.APPROVED
        leave.approved_by = payload.approver_id
        leave.approved_at = datetime.utcnow()

        # Deduct from balance
        emp_result = await db.execute(select(Employee).where(Employee.id == leave.employee_id))
        emp = emp_result.scalar_one_or_none()
        if emp:
            if leave.leave_type.value == "annual":
                emp.annual_leave_balance = max(0, emp.annual_leave_balance - leave.days_requested)
            elif leave.leave_type.value == "sick":
                emp.sick_leave_balance = max(0, emp.sick_leave_balance - leave.days_requested)
    else:
        leave.status = LeaveStatus.REJECTED
        leave.rejection_reason = payload.rejection_reason

    await db.flush()
    await db.refresh(leave)
    logger.info(f"Leave {request_id} -> {leave.status}")
    return leave


@router.delete("/{request_id}/cancel", status_code=204)
async def cancel_leave_request(request_id: str, db: AsyncSession = Depends(get_db)):
    """Cancel a pending leave request."""
    result = await db.execute(
        select(LeaveRequest).where(LeaveRequest.request_id == request_id)
    )
    leave = result.scalar_one_or_none()
    if not leave:
        raise HTTPException(status_code=404, detail="Leave request not found.")
    if leave.status != LeaveStatus.PENDING:
        raise HTTPException(status_code=400, detail="Only pending requests can be cancelled.")
    leave.status = LeaveStatus.CANCELLED
