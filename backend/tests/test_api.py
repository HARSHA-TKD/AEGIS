import os
import time

from fastapi.testclient import TestClient

from app.main import app
from app.services.scanner import risk_score

EMAIL = "operator@aegis.dev"
PASSWORD = os.environ.get("DEMO_PASSWORD", "changeme")
ADMIN_CODE = "UkVWRU5UTEE="


def login(client: TestClient) -> dict[str, str]:
    response = client.post(
        "/api/auth/login", json={"email": EMAIL, "password": PASSWORD}
    )
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['accessToken']}"}


def test_public_health_has_request_id() -> None:
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.headers["X-Request-ID"]


def test_authenticated_system_endpoints() -> None:
    with TestClient(app) as client:
        headers = login(client)
        for path in (
            "/api/dashboard",
            "/api/health",
            "/api/audit",
            "/api/notifications",
            "/api/reports/trends",
            "/api/reports/schedules",
            "/api/intel/filters",
        ):
            request_headers = (
                {**headers, "X-Admin-Code": ADMIN_CODE}
                if path == "/api/audit"
                else headers
            )
            response = client.get(path, headers=request_headers)
            assert response.status_code == 200, (path, response.text)
            assert response.headers["X-Request-ID"]


def test_intel_filter_lifecycle() -> None:
    with TestClient(app) as client:
        headers = login(client)
        created = client.post(
            "/api/intel/filters",
            headers=headers,
            json={"name": "pytest critical", "query": "log4j", "severity": "critical", "sort": "epss"},
        )
        assert created.status_code == 201, created.text
        filter_id = created.json()["id"]
        applied = client.get(f"/api/intel?filterId={filter_id}", headers=headers)
        assert applied.status_code == 200
        deleted = client.delete(f"/api/intel/filters/{filter_id}", headers=headers)
        assert deleted.status_code == 204


def test_report_schedule_lifecycle() -> None:
    with TestClient(app) as client:
        headers = login(client)
        created = client.post(
            "/api/reports/schedules",
            headers=headers,
            json={"name": "pytest weekly", "scope": "All repositories", "kind": "custom", "intervalHours": 168},
        )
        assert created.status_code == 201, created.text
        schedule_id = created.json()["id"]
        paused = client.patch(f"/api/reports/schedules/{schedule_id}?active=false", headers=headers)
        assert paused.status_code == 200
        assert paused.json()["active"] is False
        deleted = client.delete(f"/api/reports/schedules/{schedule_id}", headers=headers)
        assert deleted.status_code == 204


def test_login_creates_local_demo_account() -> None:
    email = f"pytest-{time.time_ns()}@example.com"
    payload = {"email": email, "password": "demo-pass-123"}
    with TestClient(app) as client:
        first = client.post("/api/auth/login", json=payload)
        assert first.status_code == 200, first.text
        assert first.json()["user"]["email"] == email
        assert first.json()["user"]["role"] == "viewer"
        second = client.post("/api/auth/login", json=payload)
        assert second.status_code == 200
        assert first.json()["user"]["id"] == second.json()["user"]["id"]


def test_report_export_formats() -> None:
    with TestClient(app) as client:
        headers = login(client)
        created = client.post(
            "/api/reports",
            headers=headers,
            json={"name": "pytest export", "scope": "All repositories", "kind": "custom"},
        )
        assert created.status_code == 201, created.text
        report_id = created.json()["id"]
        try:
            csv = client.get(f"/api/reports/{report_id}/export?format=csv", headers=headers)
            html = client.get(f"/api/reports/{report_id}/export?format=html", headers=headers)
            assert csv.status_code == 200
            assert "text/csv" in csv.headers["content-type"]
            assert html.status_code == 200
            assert "text/html" in html.headers["content-type"]
        finally:
            client.delete(f"/api/reports/{report_id}", headers=headers)


def test_risk_score_is_graduated() -> None:
    low = risk_score([{"severity": "low", "confidence": 100}])
    critical = risk_score([{"severity": "critical", "confidence": 100}])
    two_critical = risk_score(
        [
            {"severity": "critical", "confidence": 100},
            {"severity": "critical", "confidence": 100},
        ]
    )
    eight_critical = risk_score([{"severity": "critical", "confidence": 100}] * 8)

    assert risk_score([]) == 0
    assert 0 < low < critical < two_critical < eight_critical <= 99
    assert eight_critical < 99


def test_admin_code_controls_audit_access() -> None:
    password = "demo-pass-123"
    suffix = str(time.time_ns())
    with TestClient(app) as client:
        standard = client.post(
            "/api/auth/register",
            json={
                "name": "Standard User",
                "email": f"standard-{suffix}@example.com",
                "password": password,
            },
        )
        assert standard.status_code == 201, standard.text
        assert standard.json()["user"]["role"] == "viewer"
        standard_headers = {
            "Authorization": f"Bearer {standard.json()['accessToken']}"
        }
        denied = client.get(
            "/api/audit",
            headers={**standard_headers, "X-Admin-Code": ADMIN_CODE},
        )
        assert denied.status_code == 403

        admin = client.post(
            "/api/auth/register",
            json={
                "name": "Admin User",
                "email": f"admin-{suffix}@example.com",
                "password": password,
                "adminCode": ADMIN_CODE,
            },
        )
        assert admin.status_code == 201, admin.text
        assert admin.json()["user"]["role"] == "admin"
        admin_headers = {"Authorization": f"Bearer {admin.json()['accessToken']}"}

        missing_code = client.get("/api/audit", headers=admin_headers)
        assert missing_code.status_code == 403
        wrong_code = client.get(
            "/api/audit", headers={**admin_headers, "X-Admin-Code": "wrong"}
        )
        assert wrong_code.status_code == 403
        verified = client.post(
            "/api/audit/verify",
            headers={**admin_headers, "X-Admin-Code": ADMIN_CODE},
        )
        assert verified.status_code == 200, verified.text
        assert verified.json()["verified"] is True
        allowed = client.get(
            "/api/audit", headers={**admin_headers, "X-Admin-Code": ADMIN_CODE}
        )
        assert allowed.status_code == 200, allowed.text
