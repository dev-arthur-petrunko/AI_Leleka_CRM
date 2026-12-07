from uuid import UUID

from fastapi import APIRouter, Depends

from app.core.deps import get_current_tenant
from app.services import notify

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("")
def inbox(tenant_id: UUID = Depends(get_current_tenant)):
    """Останні сповіщення менеджера (Redis-інбокс, не губиться серед задач)."""
    return notify.pull(tenant_id)


@router.get("/unread")
def unread(tenant_id: UUID = Depends(get_current_tenant)):
    """Кількість непрочитаних — для бейджа колокольчика."""
    return {"count": notify.unread_count(tenant_id)}


@router.post("/read")
def mark_all_read(tenant_id: UUID = Depends(get_current_tenant)):
    """Позначити всі поточні сповіщення прочитаними."""
    return {"ok": True, "read_to": notify.mark_read(tenant_id)}
