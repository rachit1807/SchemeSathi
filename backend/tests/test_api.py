from uuid import uuid4

from sqlalchemy import select

from app.models import Account, SessionLocal


def register(client):
    email = f"{uuid4()}@example.org"
    response = client.post(
        "/api/auth/register", json={"email": email, "password": "demo-password-2026"}
    )
    assert response.status_code == 201, response.text
    data = response.json()
    return data, {"Authorization": "Bearer " + data["access_token"]}


def test_public_catalog_personalized_match_and_privacy(client):
    assert client.get("/api/health").json() == {"status": "ok"}
    assert (
        client.get("/api/schemes", params={"q": "PM Kisan"}).json()[0]["id"]
        == "pm-kisan"
    )
    assert (
        client.get("/api/schemes/pm-kisan").json()["official_url"]
        == "https://pmkisan.gov.in/"
    )
    matched = client.post(
        "/api/recommendations",
        json={
            "profile": {"age": 74, "indian_citizen": True},
            "scheme_id": "pm-jay-70",
        },
    ).json()
    assert matched[0]["status"] == "eligible"
    filtered = client.post("/api/extract", json={"text": "My PAN is ABCDE1234Z"})
    assert filtered.status_code == 422 and "ABCDE1234Z" not in filtered.text
    invalid = client.post(
        "/api/recommendations", json={"profile": {"passport": "X1234567"}}
    )
    assert invalid.status_code == 422 and "X1234567" not in invalid.text
    comparison = client.get(
        "/api/schemes/compare", params=[("ids", "pm-kisan"), ("ids", "ujjwala")]
    )
    assert comparison.status_code == 200 and len(comparison.json()) == 2


def test_account_profiles_saved_checklist_tracking_reminders_and_delete(client):
    owner, headers = register(client)
    _, other_headers = register(client)
    profile = client.post(
        "/api/profiles",
        headers=headers,
        json={
            "label": "My family member",
            "answers": {"state": "Bihar", "occupation": "student"},
        },
    )
    assert profile.status_code == 201
    profile_id = profile.json()["id"]
    assert client.get("/api/profiles", headers=other_headers).json() == []
    assert (
        client.delete(f"/api/profiles/{profile_id}", headers=other_headers).status_code
        == 404
    )
    route = "/api/activity/pm-usp-csss"
    first = client.patch(
        route,
        headers=headers,
        json={"saved": True, "status": "interested", "documents": ["marksheet"]},
    )
    assert first.status_code == 200, first.text
    second = client.patch(
        route, headers=headers, json={"status": "applied", "applied_date": "2026-12-16"}
    )
    assert [row["status"] for row in second.json()["history"]] == [
        "interested",
        "applied",
    ]
    assert (
        client.patch(route, headers=headers, json={"note": "OTP 1234"}).status_code
        == 422
    )
    assert client.get("/api/calendar.ics", headers=headers).status_code == 200
    export = client.get("/api/account/export", headers=headers).json()
    assert export["profiles"][0]["id"] == profile_id
    assert export["activities"][0]["documents"] == ["marksheet"]
    assert client.delete("/api/account", headers=headers).status_code == 204
    assert client.get("/api/account/export", headers=headers).status_code == 401
    assert (
        client.post(
            "/api/auth/refresh", json={"refresh_token": owner["refresh_token"]}
        ).status_code
        == 401
    )


def test_refresh_replay_and_logout(client):
    tokens, _ = register(client)
    request = {"refresh_token": tokens["refresh_token"]}
    refresh = client.post("/api/auth/refresh", json=request)
    assert refresh.status_code == 200, refresh.text
    assert client.post("/api/auth/refresh", json=request).status_code == 401
    new_headers = {"Authorization": "Bearer " + refresh.json()["access_token"]}
    assert client.post("/api/auth/logout", headers=new_headers).status_code == 204
    assert client.get("/api/auth/me", headers=new_headers).status_code == 401


def test_admin_version_history_and_feedback_review(client):
    user, user_headers = register(client)
    _, other = register(client)
    assert client.get("/api/admin/schemes", headers=user_headers).status_code == 403
    with SessionLocal.begin() as db:
        account = db.scalar(
            select(Account).where(Account.email == user["user"]["email"])
        )
        account.role = "admin"
    data = client.get("/api/admin/schemes", headers=user_headers).json()
    scheme = next(row["content"] for row in data if row["id"] == "pm-kisan")
    created = client.put(
        "/api/admin/schemes/pm-kisan", headers=user_headers, json=scheme
    )
    assert created.status_code == 200, created.text
    history = client.get(
        "/api/admin/schemes/pm-kisan/versions", headers=user_headers
    ).json()
    assert [row["revision"] for row in history] == [1, 0]
    feedback = client.post(
        "/api/schemes/pm-kisan/feedback",
        headers=other,
        json={"kind": "report", "message": "Review the registration steps."},
    )
    assert feedback.status_code == 201
    reports = client.get("/api/admin/reports", headers=user_headers).json()
    assert (
        client.post(
            f"/api/admin/reports/{reports[0]['id']}/review", headers=user_headers
        ).status_code
        == 200
    )
    archived = client.post("/api/admin/schemes/pm-kisan/archive", headers=user_headers)
    assert archived.status_code == 200
    assert client.get("/api/schemes/pm-kisan").status_code == 404
    assert (
        client.put(
            "/api/admin/schemes/pm-kisan", headers=user_headers, json=scheme
        ).status_code
        == 200
    )


def test_csv_roundtrip_and_aggregate_metrics(client):
    user, headers = register(client)
    with SessionLocal.begin() as db:
        account = db.scalar(
            select(Account).where(Account.email == user["user"]["email"])
        )
        account.role = "admin"

    assert client.get("/api/schemes", params={"q": "PM Kisan"}).status_code == 200
    result = client.post(
        "/api/recommendations",
        json={
            "profile": {
                "age": 75,
                "indian_citizen": True,
                "occupation": "senior citizen",
            },
            "record_metrics": True,
        },
    )
    assert result.status_code == 200
    metrics = client.get("/api/admin/analytics", headers=headers).json()
    assert metrics["evaluations"] >= 1
    assert any(row["id"] == "pm-kisan" for row in metrics["top_schemes"])
    assert any(row["name"] == "senior citizen" for row in metrics["profile_types"])
    csv = client.get("/api/admin/export", params={"format": "csv"}, headers=headers)
    assert csv.status_code == 200
    restored = client.post(
        "/api/admin/import/csv", headers=headers, json={"csv_text": csv.text}
    )
    assert restored.status_code == 200, restored.text
    assert restored.json()["imported"] >= 13


def test_private_search_and_public_discovery(client):
    response = client.post("/api/search", json={"text": "PM Kisan"})
    assert response.status_code == 200
    assert response.headers["Cache-Control"] == "no-store"
    assert response.json()[0]["id"] == "pm-kisan"
    blocked = client.post("/api/search", json={"text": "My OTP 1313"})
    assert blocked.status_code == 422
    assert "1313" not in blocked.text
    discovery = client.get("/api/discover").json()
    assert "pm-kisan" in discovery["trending"]
    assert len(discovery["recent"]) > 0


def test_community_count_and_private_tracker_reference(client):
    _, headers = register(client)
    route = "/api/schemes/pm-kisan"
    before = client.get(route).json()["reported_applications"]
    for _ in range(2):
        outcome = client.post(
            f"{route}/feedback", headers=headers, json={"kind": "applied"}
        )
        assert outcome.status_code == 201
    assert client.get(route).json()["reported_applications"] == before + 1
    target = "/api/activity/pm-kisan"
    valid = client.patch(
        target, headers=headers, json={"reference": "Family farm application"}
    )
    assert (
        valid.status_code == 200
        and valid.json()["reference"] == "Family farm application"
    )
    rejected = client.patch(target, headers=headers, json={"reference": "ABCDE1234Z"})
    assert rejected.status_code == 422 and "ABCDE1234Z" not in rejected.text
