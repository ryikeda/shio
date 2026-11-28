from app.core.security import sign_oauth_state
from app.services import google_oauth


def _login(client, monkeypatch, *, email, name, sub, invite_token=None, refresh_token="rt-123"):
    monkeypatch.setattr(
        google_oauth,
        "exchange_code_for_tokens",
        lambda code: google_oauth.GoogleTokens(
            {
                "access_token": "at",
                "refresh_token": refresh_token,
                "id_token": "fake-id-token",
                "expires_in": 3600,
                "scope": "",
            }
        ),
    )
    monkeypatch.setattr(
        google_oauth,
        "verify_id_token",
        lambda token: google_oauth.GoogleIdentity({"sub": sub, "email": email, "name": name}),
    )
    state = sign_oauth_state(invite_token)
    return client.get(f"/api/auth/google/callback?code=fake&state={state}", follow_redirects=False)


def test_me_unauthenticated(client):
    res = client.get("/api/me")
    assert res.status_code == 401


def test_signup_creates_household_and_session(client, monkeypatch):
    res = _login(client, monkeypatch, email="rafael@example.com", name="Rafael", sub="sub-rafael")
    assert res.status_code in (302, 307)
    assert "shio_session" in res.cookies

    res = client.get("/api/me")
    assert res.status_code == 200
    body = res.json()
    assert body["user"]["email"] == "rafael@example.com"
    assert body["household"]["name"] == "Rafael's household"
    assert body["household"]["settings"]["default_servings"] == 4
    assert body["household"]["settings"]["stores"][0] == "AEON"


def test_invite_flow(client, monkeypatch):
    _login(client, monkeypatch, email="rafael@example.com", name="Rafael", sub="sub-rafael")
    me = client.get("/api/me").json()
    household_id = me["household"]["id"]

    res = client.post("/api/household/invites", json={"email": "partner@example.com"})
    assert res.status_code == 201
    token = res.json()["invite"]["token"]
    assert res.json()["invite_link"].endswith(f"/invite/{token}")

    client.post("/api/auth/logout")

    res = _login(
        client,
        monkeypatch,
        email="partner@example.com",
        name="Partner",
        sub="sub-partner",
        invite_token=token,
    )
    assert res.status_code in (302, 307)
    assert res.headers["location"].endswith(f"/invite/{token}")

    me = client.get("/api/me").json()
    assert me["household"]["id"] == household_id

    res = client.post(f"/api/household/invites/{token}/accept")
    assert res.status_code == 200
    assert res.json()["id"] == household_id

    # Can't accept twice
    res = client.post(f"/api/household/invites/{token}/accept")
    assert res.status_code == 400


def test_settings_update(client, monkeypatch):
    _login(client, monkeypatch, email="rafael@example.com", name="Rafael", sub="sub-rafael")

    res = client.patch("/api/household/settings", json={"default_servings": 5})
    assert res.status_code == 200
    body = res.json()
    assert body["settings"]["default_servings"] == 5
    assert body["settings"]["dinner_time"] == "18:30"  # untouched fields keep their default
