"""Інбокс сповіщень менеджера на Redis (черга з ТЗ).

push — _notify в actions сюди пушить; pull — GET /notifications забирає;
unread — окремий лічильник (не порівняння секунд: нове в ту саму секунду
теж має піднімати бейдж); mark_read — обнуляє лічильник.
Якщо Redis недоступний — повертаємо [] / 0 (задачі-бекап створює _notify).
"""

import json
import time
from uuid import UUID

import redis

from app.core.config import settings


def _client() -> redis.Redis:
    return redis.Redis.from_url(settings.REDIS_URL, socket_connect_timeout=2)


def _list_key(tenant_id: UUID) -> str:
    return f"notif:{tenant_id}"


def _unread_key(tenant_id: UUID) -> str:
    return f"notif_unread:{tenant_id}"


def push(tenant_id: UUID, text: str, kind: str = "notify",
         ref: dict | None = None) -> bool:
    try:
        c = _client()
        c.lpush(_list_key(tenant_id), json.dumps({
            "text": text, "kind": kind, "ref": ref or {},
            "ts": int(time.time()),
        }))
        c.ltrim(_list_key(tenant_id), 0, 99)  # останні 100
        c.incr(_unread_key(tenant_id))
        return True
    except Exception:
        return False


def pull(tenant_id: UUID, limit: int = 20) -> list[dict]:
    try:
        raw = _client().lrange(_list_key(tenant_id), 0, limit - 1)
        return [json.loads(x) for x in raw]
    except Exception:
        return []


def mark_read(tenant_id: UUID) -> int:
    """Позначає все прочитаним (лічильник → 0). Повертає 0 для симетрії API."""
    try:
        _client().set(_unread_key(tenant_id), 0)
    except Exception:
        return 0
    return 0


def unread_count(tenant_id: UUID) -> int:
    """Скільки сповіщень не прочитано (лічильник, виставлений push)."""
    try:
        v = _client().get(_unread_key(tenant_id))
        return max(0, int(v or 0))
    except Exception:
        return 0
