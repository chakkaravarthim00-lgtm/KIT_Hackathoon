"""
Employee API - CRUD operations for employee management.
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import uuid
import logging

from app.database.db import get_db
from app.database.models import Employee, EmploymentStatus
from app.database.schema import EmployeeCreate, EmployeeUpdate, EmployeeResponse

router = APIRouter()
logger = logging.getLogger(__name__)


def _generate_employee_id() -> str:
    """Generate unique employee ID like EMP-001234."""
    return f"EMP-{str(uuid.uuid4().int)[:6]}"


@router.get("/", response_model=List[EmployeeResponse])
async def list_employees(
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
):
    """List all active employees."""
    result = await db.execute(
        select(Employee)
        .where(Employee.is_active == True)
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()


@router.get("/{employee_id}", response_model=EmployeeResponse)
async def get_employee(employee_id: str, db: AsyncSession = Depends(get_db)):
    """Get a single employee by employee_id or numeric id."""
    result = await db.execute(
        select(Employee).where(
            (Employee.employee_id == employee_id) | (Employee.id == employee_id)
        )
    )
    emp = result.scalar_one_or_none()
    if not emp:
        raise HTTPException(status_code=404, detail=f"Employee '{employee_id}' not found.")
    return emp


@router.post("/", response_model=EmployeeResponse, status_code=201)
async def create_employee(payload: EmployeeCreate, db: AsyncSession = Depends(get_db)):
    """Create a new employee record."""
    # Check for duplicate email
    existing = await db.execute(select(Employee).where(Employee.email == payload.email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="An employee with this email already exists.")

    employee = Employee(
        **payload.model_dump(),
        employee_id=_generate_employee_id(),
        status=EmploymentStatus.ONBOARDING,
    )
    db.add(employee)
    await db.flush()
    await db.refresh(employee)
    logger.info(f"New employee created: {employee.employee_id}")
    return employee


@router.patch("/{employee_id}", response_model=EmployeeResponse)
async def update_employee(
    employee_id: str,
    payload: EmployeeUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update employee record."""
    result = await db.execute(
        select(Employee).where(Employee.employee_id == employee_id)
    )
    emp = result.scalar_one_or_none()
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found.")

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(emp, field, value)

    await db.flush()
    await db.refresh(emp)
    return emp


@router.delete("/{employee_id}", status_code=204)
async def deactivate_employee(employee_id: str, db: AsyncSession = Depends(get_db)):
    """Soft-delete (deactivate) an employee. Requires human HR approval in production."""
    result = await db.execute(
        select(Employee).where(Employee.employee_id == employee_id)
    )
    emp = result.scalar_one_or_none()
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found.")

    emp.is_active = False
    emp.status = EmploymentStatus.TERMINATED
    logger.warning(f"Employee deactivated: {employee_id}")
