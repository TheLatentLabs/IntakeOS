"""API surface via FastAPI TestClient."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["client"] == "acme-staffing"


def test_ingest_json_routes_hot(client, strong_resume):
    r = client.post(
        "/api/v1/ingest/manual/json",
        json={"text": strong_resume, "source": "test"},
    )
    assert r.status_code == 200
    lead = r.json()
    assert lead["tag"] == "HOT"
    assert lead["status"] == "routed"


def test_ingest_empty_text_rejected(client):
    r = client.post("/api/v1/ingest/manual/json", json={"text": "   "})
    assert r.status_code == 400


def test_ingest_form_file(client, strong_resume):
    r = client.post(
        "/api/v1/ingest/manual",
        files={"file": ("resume.txt", strong_resume.encode(), "text/plain")},
        data={"source": "upload"},
    )
    assert r.status_code == 200
    lead = r.json()
    assert lead["source"].startswith("upload:resume.txt")
    assert lead["extraction"]["fields"]["email"] == "priya.sharma@example.com"


def test_unsupported_file_returns_415(client):
    r = client.post(
        "/api/v1/ingest/manual",
        files={"file": ("pic.png", b"\x89PNG\x00", "image/png")},
    )
    assert r.status_code == 415


def test_list_and_get_lead(client, strong_resume, sparse_message):
    client.post("/api/v1/ingest/manual/json", json={"text": strong_resume})
    client.post("/api/v1/ingest/manual/json", json={"text": sparse_message})

    routed = client.get("/api/v1/leads", params={"status": "routed"}).json()
    assert len(routed) == 1
    assert routed[0]["tag"] == "HOT"

    review = client.get("/api/v1/leads", params={"status": "review"}).json()
    assert len(review) == 1

    lead_id = routed[0]["id"]
    one = client.get(f"/api/v1/leads/{lead_id}")
    assert one.status_code == 200
    assert one.json()["id"] == lead_id


def test_get_missing_lead_404(client):
    r = client.get("/api/v1/leads/ld_doesnotexist")
    assert r.status_code == 404


def test_review_queue_and_correct_flow(client, sparse_message):
    held = client.post("/api/v1/ingest/manual/json", json={"text": sparse_message}).json()
    assert held["status"] == "review"

    queue = client.get("/api/v1/review").json()
    assert any(x["id"] == held["id"] for x in queue)

    r = client.post(
        f"/api/v1/review/{held['id']}/correct",
        json={"fields": {"name": "A B", "email": "a@b.com", "years_experience": 3, "skills": ["python"]}},
    )
    assert r.status_code == 200
    assert r.json()["status"] == "routed"
    assert r.json()["tag"] == "WARM"


def test_review_reject(client, sparse_message):
    held = client.post("/api/v1/ingest/manual/json", json={"text": sparse_message}).json()
    r = client.post(f"/api/v1/review/{held['id']}/reject", json={"reason": "spam"})
    assert r.status_code == 200
    assert r.json()["status"] == "rejected"


def test_approve_non_review_lead_conflicts(client, strong_resume):
    routed = client.post("/api/v1/ingest/manual/json", json={"text": strong_resume}).json()
    r = client.post(f"/api/v1/review/{routed['id']}/approve")
    assert r.status_code == 409


def test_correct_requires_fields(client, sparse_message):
    held = client.post("/api/v1/ingest/manual/json", json={"text": sparse_message}).json()
    r = client.post(f"/api/v1/review/{held['id']}/correct", json={"fields": {}})
    assert r.status_code == 400


def test_stats(client, strong_resume, sparse_message):
    client.post("/api/v1/ingest/manual/json", json={"text": strong_resume})
    client.post("/api/v1/ingest/manual/json", json={"text": sparse_message})
    s = client.get("/api/v1/stats").json()
    assert s["total_leads"] == 2
    assert s["by_status"]["routed"] == 1
    assert s["by_status"]["review"] == 1
    assert s["by_tag"]["HOT"] == 1
    assert 0.0 <= s["review_rate"] <= 1.0
