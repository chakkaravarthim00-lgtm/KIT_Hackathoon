"""
Email Service - Sends HR notifications and alerts via SMTP.
"""

import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging

from app.config import settings

logger = logging.getLogger(__name__)


async def _send_email(to: str, subject: str, html_body: str) -> bool:
    """Core async SMTP sender."""
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = settings.email_from
    msg["To"] = to
    msg.attach(MIMEText(html_body, "html"))

    try:
        await aiosmtplib.send(
            msg,
            hostname=settings.smtp_host,
            port=settings.smtp_port,
            username=settings.smtp_user,
            password=settings.smtp_password,
            start_tls=True,
        )
        logger.info(f"Email sent to {to}: {subject}")
        return True
    except Exception as e:
        logger.error(f"Email send failed to {to}: {e}")
        return False


async def send_welcome_email(to_email: str, employee_name: str, welcome_message: str) -> bool:
    """Send welcome email to a new employee."""
    html = f"""
    <html><body style="font-family: Arial, sans-serif; color: #333; padding: 24px;">
      <h2 style="color: #2563EB;">Welcome to the Team, {employee_name}! 🎉</h2>
      <p>{welcome_message}</p>
      <hr/>
      <h3>Your Onboarding Checklist</h3>
      <p>Please log in to the HR Portal to view and complete your onboarding tasks:</p>
      <a href="http://localhost:3000/onboarding" style="
        background:#2563EB;color:white;padding:10px 20px;
        border-radius:6px;text-decoration:none;display:inline-block;margin-top:8px;">
        View Onboarding Tasks →
      </a>
      <p style="margin-top:24px;color:#666;font-size:12px;">
        This is an automated message from the HR AI Platform. Reply to hr@company.com for help.
      </p>
    </body></html>
    """
    return await _send_email(to_email, f"Welcome aboard, {employee_name}! 🎉", html)


async def send_leave_notification(employee, leave_request) -> bool:
    """Notify manager about a pending leave request."""
    html = f"""
    <html><body style="font-family: Arial, sans-serif; color: #333; padding: 24px;">
      <h2 style="color: #D97706;">Leave Request Pending Approval</h2>
      <table style="border-collapse:collapse;width:100%;margin-top:16px;">
        <tr><td style="padding:8px;border:1px solid #ddd;font-weight:bold;">Employee</td>
            <td style="padding:8px;border:1px solid #ddd;">{employee.full_name}</td></tr>
        <tr><td style="padding:8px;border:1px solid #ddd;font-weight:bold;">Leave Type</td>
            <td style="padding:8px;border:1px solid #ddd;">{leave_request.leave_type}</td></tr>
        <tr><td style="padding:8px;border:1px solid #ddd;font-weight:bold;">Start Date</td>
            <td style="padding:8px;border:1px solid #ddd;">{leave_request.start_date.strftime('%Y-%m-%d')}</td></tr>
        <tr><td style="padding:8px;border:1px solid #ddd;font-weight:bold;">End Date</td>
            <td style="padding:8px;border:1px solid #ddd;">{leave_request.end_date.strftime('%Y-%m-%d')}</td></tr>
        <tr><td style="padding:8px;border:1px solid #ddd;font-weight:bold;">Days</td>
            <td style="padding:8px;border:1px solid #ddd;">{leave_request.days_requested}</td></tr>
        <tr><td style="padding:8px;border:1px solid #ddd;font-weight:bold;">Reason</td>
            <td style="padding:8px;border:1px solid #ddd;">{leave_request.reason or 'N/A'}</td></tr>
      </table>
      <div style="margin-top:20px;">
        <a href="http://localhost:3000/hr/leave/{leave_request.request_id}/approve"
           style="background:#16A34A;color:white;padding:10px 20px;border-radius:6px;text-decoration:none;margin-right:12px;">
          ✅ Approve
        </a>
        <a href="http://localhost:3000/hr/leave/{leave_request.request_id}/reject"
           style="background:#DC2626;color:white;padding:10px 20px;border-radius:6px;text-decoration:none;">
          ❌ Reject
        </a>
      </div>
      <p style="margin-top:24px;color:#666;font-size:12px;">Request ID: {leave_request.request_id}</p>
    </body></html>
    """
    return await _send_email(
        settings.smtp_user,  # In prod, send to manager's email
        f"Leave Request: {employee.full_name} [{leave_request.request_id}]",
        html,
    )


async def send_leave_status_update(employee_email: str, employee_name: str, request_id: str, status: str, reason: str = None) -> bool:
    """Notify employee of leave approval/rejection."""
    color = "#16A34A" if status == "approved" else "#DC2626"
    icon = "✅" if status == "approved" else "❌"
    html = f"""
    <html><body style="font-family: Arial, sans-serif; color: #333; padding: 24px;">
      <h2 style="color: {color};">{icon} Leave Request {status.title()}</h2>
      <p>Dear {employee_name},</p>
      <p>Your leave request <strong>{request_id}</strong> has been <strong style="color:{color};">{status}</strong>.</p>
      {"<p><strong>Reason:</strong> " + reason + "</p>" if reason else ""}
      <a href="http://localhost:3000/leave" style="
        background:#2563EB;color:white;padding:10px 20px;
        border-radius:6px;text-decoration:none;display:inline-block;margin-top:12px;">
        View My Leave Requests →
      </a>
    </body></html>
    """
    return await _send_email(employee_email, f"Leave Request {status.title()} – {request_id}", html)
