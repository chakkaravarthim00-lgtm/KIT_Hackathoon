"""
General utility helpers used across the platform.
"""

import re
import uuid
import hashlib
from datetime import datetime, date
from typing import Any, Optional


def generate_id(prefix: str = "") -> str:
    """Generate a short unique ID with optional prefix."""
    short = str(uuid.uuid4().int)[:8]
    return f"{prefix}-{short}" if prefix else short


def hash_password(password: str) -> str:
    """Simple SHA256 hash (use passlib bcrypt in production)."""
    return hashlib.sha256(password.encode()).hexdigest()


def format_date(dt: Optional[datetime]) -> str:
    """Format datetime to readable string."""
    if not dt:
        return "N/A"
    if isinstance(dt, str):
        return dt[:10]
    return dt.strftime("%d %b %Y")


def date_diff_days(start: datetime, end: datetime) -> int:
    """Return number of calendar days between two dates."""
    delta = end - start
    return max(0, delta.days + 1)


def sanitize_text(text: str) -> str:
    """Remove special characters from user input."""
    return re.sub(r"[^\w\s.,!?'-]", "", text).strip()


def truncate(text: str, max_len: int = 100) -> str:
    """Truncate text to max_len characters."""
    return text if len(text) <= max_len else text[:max_len - 3] + "..."


def paginate(items: list, page: int = 1, page_size: int = 20) -> dict:
    """Return paginated slice of a list."""
    total = len(items)
    start = (page - 1) * page_size
    end = start + page_size
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": (total + page_size - 1) // page_size,
        "items": items[start:end],
    }


def build_api_response(data: Any = None, message: str = "Success", success: bool = True) -> dict:
    """Standardised API response envelope."""
    return {
        "success": success,
        "message": message,
        "data": data,
        "timestamp": datetime.utcnow().isoformat(),
    }


def is_working_day(dt: datetime) -> bool:
    """Return True if date is Monday-Friday."""
    return dt.weekday() < 5
