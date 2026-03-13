"""
SQLAlchemy ORM Models for the HR Platform
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, Float, Text, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.db import Base
import enum


class EmploymentStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    ONBOARDING = "onboarding"
    OFFBOARDING = "offboarding"
    TERMINATED = "terminated"


class LeaveStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"


class LeaveType(str, enum.Enum):
    ANNUAL = "annual"
    SICK = "sick"
    MATERNITY = "maternity"
    PATERNITY = "paternity"
    UNPAID = "unpaid"
    EMERGENCY = "emergency"


class Employee(Base):
    __tablename__ = "employees"

    id              = Column(Integer, primary_key=True, index=True)
    employee_id     = Column(String(20), unique=True, index=True, nullable=False)
    first_name      = Column(String(100), nullable=False)
    last_name       = Column(String(100), nullable=False)
    email           = Column(String(255), unique=True, index=True, nullable=False)
    phone           = Column(String(20))
    department      = Column(String(100))
    job_title       = Column(String(150))
    manager_id      = Column(Integer, ForeignKey("employees.id"), nullable=True)
    hire_date       = Column(DateTime(timezone=True))
    status          = Column(Enum(EmploymentStatus), default=EmploymentStatus.ONBOARDING)
    annual_leave_balance = Column(Float, default=21.0)
    sick_leave_balance   = Column(Float, default=10.0)
    is_active       = Column(Boolean, default=True)
    created_at      = Column(DateTime(timezone=True), server_default=func.now())
    updated_at      = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    leave_requests  = relationship("LeaveRequest", back_populates="employee", foreign_keys="LeaveRequest.employee_id")
    manager         = relationship("Employee", remote_side=[id])

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def __repr__(self):
        return f"<Employee {self.employee_id} - {self.full_name}>"


class LeaveRequest(Base):
    __tablename__ = "leave_requests"

    id              = Column(Integer, primary_key=True, index=True)
    request_id      = Column(String(30), unique=True, index=True)
    employee_id     = Column(Integer, ForeignKey("employees.id"), nullable=False)
    leave_type      = Column(Enum(LeaveType), nullable=False)
    start_date      = Column(DateTime(timezone=True), nullable=False)
    end_date        = Column(DateTime(timezone=True), nullable=False)
    days_requested  = Column(Float, nullable=False)
    reason          = Column(Text)
    status          = Column(Enum(LeaveStatus), default=LeaveStatus.PENDING)
    approved_by     = Column(Integer, ForeignKey("employees.id"), nullable=True)
    approved_at     = Column(DateTime(timezone=True), nullable=True)
    rejection_reason= Column(Text, nullable=True)
    created_at      = Column(DateTime(timezone=True), server_default=func.now())
    updated_at      = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    employee        = relationship("Employee", back_populates="leave_requests", foreign_keys=[employee_id])
    approver        = relationship("Employee", foreign_keys=[approved_by])

    def __repr__(self):
        return f"<LeaveRequest {self.request_id} - {self.status}>"


class OnboardingTask(Base):
    __tablename__ = "onboarding_tasks"

    id              = Column(Integer, primary_key=True, index=True)
    employee_id     = Column(Integer, ForeignKey("employees.id"), nullable=False)
    task_name       = Column(String(200), nullable=False)
    description     = Column(Text)
    is_completed    = Column(Boolean, default=False)
    completed_at    = Column(DateTime(timezone=True), nullable=True)
    due_date        = Column(DateTime(timezone=True), nullable=True)
    order_index     = Column(Integer, default=0)
    created_at      = Column(DateTime(timezone=True), server_default=func.now())


class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id              = Column(Integer, primary_key=True, index=True)
    session_id      = Column(String(50), unique=True, index=True)
    employee_id     = Column(Integer, ForeignKey("employees.id"), nullable=True)
    messages        = Column(Text, default="[]")  # JSON stored as text
    created_at      = Column(DateTime(timezone=True), server_default=func.now())
    updated_at      = Column(DateTime(timezone=True), onupdate=func.now())


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id              = Column(Integer, primary_key=True, index=True)
    action          = Column(String(100), nullable=False)
    entity_type     = Column(String(50))
    entity_id       = Column(String(50))
    performed_by    = Column(Integer, ForeignKey("employees.id"), nullable=True)
    details         = Column(Text)
    ip_address      = Column(String(45))
    created_at      = Column(DateTime(timezone=True), server_default=func.now())
