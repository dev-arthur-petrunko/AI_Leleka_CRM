"""Виручка по каналах: суми/кількості і нуль для порожнього."""

import uuid

from tests.conftest import make_tenant, make_user, auth_headers


def test_revenue_by_source(client, db):
    from app.models import Order
    from app.services.orders import upsert_order

    t = make_tenant(db, slug=f"rs-{uuid.uuid4().hex[:6]}")
    u = make_user(db, t, role="owner")
    h = auth_headers(u)
    for src, total in (("prom", 100), ("pr om".replace(" ", ""), 0), ("rozetka", 200)):
        if total == 0:
            continue
        upsert_order(db, t.id, {"source": src, "external_id": f"{src}-1",
                                "client_name": f"К{src}", "phone": "0501111111",
                                "total": total}, origin="test")
    for o in db.query(Order).filter(Order.tenant_id == t.id).all():
        o.payment_status = "paid"
    db.commit()
    r = client.get("/analytics/shop/revenue?days=30", headers=h).json()
    srcs = {x["source"]: x for x in r["by_source"]}
    assert srcs["prom"]["total"] == 100.0
    assert srcs["rozetka"]["total"] == 200.0
    # порядок — від більшої суми
    assert r["by_source"][0]["source"] == "rozetka"


def test_revenue_by_source_empty(client, db):
    t = make_tenant(db)
    u = make_user(db, t, role="owner")
    h = auth_headers(u)
    r = client.get("/analytics/shop/revenue?days=7", headers=h).json()
    assert r["by_source"] == []
    assert r["by_day"] == []
    assert r["aov"] == 0
