"""
Pydantic schemas for request/response validation.
"""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class EmploymentStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    ONBOARDING = "onboarding"
    OFFBOARDING = "offboarding"
    TERMINATED = "terminated"


class LeaveStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"


class LeaveType(str, Enum):
    ANNUAL = "annual"
    SICK = "sick"
    MATERNITY = "maternity"
    PATERNITY = "paternity"
    UNPAID = "unpaid"
    EMERGENCY = "emergency"


# ── Employee Schemas ──────────────────────────────────────────
class EmployeeCreate(BaseModel):
    first_name:  str
    last_name:   str
    email:       EmailStr
    phone:       Optional[str] = None
    department:  Optional[str] = None
    job_title:   Optional[str] = None
    manager_id:  Optional[int] = None
    hire_date:   Optional[datetime] = None


class EmployeeUpdate(BaseModel):
    phone:       Optional[str] = None
    department:  Optional[str] = None
    job_title:   Optional[str] = None
    manager_id:  Optional[int] = None
    status:      Optional[EmploymentStatus] = None


class EmployeeResponse(BaseModel):
    id:                   int
    employee_id:          str
    first_name:           str
    last_name:            str
    email:                str
    phone:                Optional[str]
    department:           Optional[str]
    job_title:            Optional[str]
    status:               str
    annual_leave_balance: float
    sick_leave_balance:   float
    hire_date:            Optional[datetime]
    created_at:           datetime

    class Config:
        from_attributes = True


# ── Leave Schemas ─────────────────────────────────────────────
class LeaveRequestCreate(BaseModel):
    employee_id:   int
    leave_type:    LeaveType
    start_date:    datetime
    end_date:      datetime
    reason:        Optional[str] = None


class LeaveRequestResponse(BaseModel):
    id:             int
    request_id:     str
    employee_id:    int
    leave_type:     str
    start_date:     datetime
    end_date:       datetime
    days_requested: float
    reason:         Optional[str]
    status:         str
    created_at:     datetime

    class Config:
        from_attributes = True


class LeaveApprovalRequest(BaseModel):
    approved: bool
    rejection_reason: Optional[str] = None
    approver_id: int


# ── Onboarding Schemas ────────────────────────────────────────
class OnboardingTaskResponse(BaseModel):
    id:           int
    task_name:    str
    description:  Optional[str]
    is_completed: bool
    completed_at: Optional[datetime]
    due_date:     Optional[datetime]
    order_index:  int

    class Config:
        from_attributes = True


# ── Chatbot Schemas ───────────────────────────────────────────
class ChatMessage(BaseModel):
    role:    str = Field(..., pattern="^(user|assistant)$")
    content: str


class ChatRequest(BaseModel):
    session_id:  str
    message:     str
    employee_id: Optional[int] = None
    history:     Optional[List[ChatMessage]] = []


class ChatResponse(BaseModel):
    session_id: str
    reply:      str
    intent:     Optional[str] = None
    action:     Optional[dict] = None
