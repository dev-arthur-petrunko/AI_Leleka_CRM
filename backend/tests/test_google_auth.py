"""Google Sign-In: перевірка claims, ізоляція тенантів, підтвердження пошти."""

import uuid

from tests.conftest import make_tenant, make_user


def _patch(monkeypatch, claims: dict, client_id: str = "test-client"):
    from app.api import auth as auth_mod

    monkeypatch.setattr(auth_mod, "_google_verify", lambda t: claims)
    monkeypatch.setattr(auth_mod.settings, "GOOGLE_CLIENT_ID", client_id)


def _claims(user, **over):
    c = {"email": user.email, "email_verified": True,
         "iss": "https://accounts.google.com", "sub": uuid.uuid4().hex}
    c.update(over)
    return c


def test_disabled(client, monkeypatch):
    from app.api import auth as auth_mod

    monkeypatch.setattr(auth_mod.settings, "GOOGLE_CLIENT_ID", "")
    r = client.post("/auth/google", json={"id_token": "x"})
    assert r.status_code == 501


def test_status_endpoint(client):
    r = client.get("/auth/google").json()
    assert set(r) == {"enabled", "client_id"}


def test_login_ok(client, db, monkeypatch):
    t = make_tenant(db, slug=f"g-{uuid.uuid4().hex[:6]}")
    u = make_user(db, t, role="owner")
    u.email_confirmed = True
    db.commit()
    _patch(monkeypatch, _claims(u))
    r = client.post("/auth/google", json={"id_token": "tok"})
    assert r.status_code == 200, r.text
    j = r.json()
    assert j["access_token"] and j["refresh_token"]


def test_login_needs_verified_email(client, db, monkeypatch):
    t = make_tenant(db)
    u = make_user(db, t, role="owner")
    _patch(monkeypatch, _claims(u, email_verified=False))
    r = client.post("/auth/google", json={"id_token": "tok"})
    assert r.status_code == 403


def test_login_needs_confirmed_email(client, db, monkeypatch):
    """Атака «зареєструвати жертву першим» — без підтвердження вхід заборонений."""
    t = make_tenant(db, slug=f"c-{uuid.uuid4().hex[:6]}")
    u = make_user(db, t, role="owner")
    u.email_confirmed = False
    db.commit()
    _patch(monkeypatch, _claims(u))
    r = client.post("/auth/google", json={"id_token": "tok"})
    assert r.status_code == 403
    assert "Підтвердіть" in r.json()["detail"]


def test_login_unknown_email(client, db, monkeypatch):
    class Fake:
        email = "nobody@nowhere.ua"

    _patch(monkeypatch, _claims(Fake()))
    r = client.post("/auth/google", json={"id_token": "tok"})
    assert r.status_code == 401


def test_duplicate_email_needs_slug(client, db, monkeypatch):
    email = f"dup{uuid.uuid4().hex[:6]}@t.ua"
    t1 = make_tenant(db, slug=f"a-{uuid.uuid4().hex[:6]}")
    t2 = make_tenant(db, slug=f"b-{uuid.uuid4().hex[:6]}")
    u1 = make_user(db, t1, role="owner", email=email)
    make_user(db, t2, role="owner", email=email)
    u1.email_confirmed = True
    db.commit()
    _patch(monkeypatch, _claims(u1))
    r = client.post("/auth/google", json={"id_token": "tok"})
    assert r.status_code == 400
    # зі slug — вхід саме в компанію u1
    r = client.post("/auth/google",
                    json={"id_token": "tok", "slug": t1.slug})
    assert r.status_code == 200, r.text
    # чужий slug — не логінимо
    r = client.post("/auth/google",
                    json={"id_token": "tok", "slug": "no-such-slug"})
    assert r.status_code == 401


def test_inactive_user(client, db, monkeypatch):
    t = make_tenant(db, slug=f"i-{uuid.uuid4().hex[:6]}")
    u = make_user(db, t, role="manager")
    u.is_active = False
    db.commit()
    _patch(monkeypatch, _claims(u))
    r = client.post("/auth/google", json={"id_token": "tok"})
    assert r.status_code == 401


def test_bad_token_rejected(client, monkeypatch):
    """Мережева перевірка кидає 401 на невалідному токені."""
    from app.api import auth as auth_mod

    def _boom(t):
        from fastapi import HTTPException

        raise HTTPException(401, "Невалідний Google ID-токен")

    monkeypatch.setattr(auth_mod, "_google_verify", _boom)
    monkeypatch.setattr(auth_mod.settings, "GOOGLE_CLIENT_ID", "test-client")
    r = client.post("/auth/google", json={"id_token": "garbage"})
    assert r.status_code == 401
