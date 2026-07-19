"""Audit logging service."""
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import AuditLog


async def log_action(
    db: AsyncSession,
    action: str,
    user_id: uuid.UUID | None = None,
    resource: str | None = None,
    resource_id: str | None = None,
    ip_address: str | None = None,
    details: dict | None = None,
) -> None:
    """Persist an audit log entry (non-blocking, best-effort)."""
    try:
        log = AuditLog(
            user_id=user_id,
            action=action,
            resource=resource,
            resource_id=resource_id,
            ip_address=ip_address,
            details=details,
        )
        db.add(log)
        await db.flush()
    except Exception:
        pass  # Audit log failures must not break main flow
