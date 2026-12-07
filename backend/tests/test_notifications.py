"""Сповіщення: прочитано/непрочитано на Redis, бейдж гасне."""

import uuid

from tests.conftest import make_tenant, make_user, auth_headers


def test_notifications_read_flow(client, db):
    from app.services import notify

    t = make_tenant(db, slug=f"nt-{uuid.uuid4().hex[:6]}")
    u = make_user(db, t, role="manager")
    h = auth_headers(u)
    assert notify.push(t.id, "Тест 1", kind="feed_error") is True
    assert notify.push(t.id, "Тест 2", kind="notify") is True
    items = client.get("/notifications", headers=h).json()
    assert len(items) >= 2, items
    assert items[0]["text"] in ("Тест 1", "Тест 2")
    unread = client.get("/notifications/unread", headers=h).json()
    assert unread["count"] >= 2, unread
    r = client.post("/notifications/read", headers=h)
    assert r.json()["ok"] is True
    assert client.get("/notifications/unread", headers=h).json()["count"] == 0
    # нове після прочитання знову піднімає бейдж
    notify.push(t.id, "Нове", kind="notify")
    assert client.get("/notifications/unread", headers=h).json()["count"] == 1
    # ізоляція: чужий тенант не бачить
    t2 = make_tenant(db)
    u2 = make_user(db, t2, role="manager")
    assert client.get("/notifications", headers=auth_headers(u2)).json() == []
    assert client.get("/notifications/unread", headers=auth_headers(u2)).json()["count"] == 0
    # без токена — 401
    assert client.get("/notifications/unread").status_code == 401
