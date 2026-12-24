from __future__ import annotations

from fastapi.testclient import TestClient

from server import create_app


def test_harvest_health_and_ui() -> None:
    client = TestClient(create_app())
    r = client.get("/")
    assert r.status_code == 200
    assert "Harvest Zero" in r.text

    h = client.get("/api/health")
    assert h.status_code == 200
    assert h.json()["records"] == 540


def test_harvest_optimize_benchmark_ledger_and_export() -> None:
    client = TestClient(create_app())

    opt = client.post(
        "/api/optimize",
        json={"day": "Monday", "weather": "Sunny", "meal_type": "Lunch", "attendance": 480, "planned_qty": 95.0},
    )
    assert opt.status_code == 200
    d = opt.json()
    assert d["prediction"]["waste_kg"] > 0
    assert len(d["optimization"]["curve"]) == 19
    assert d["optimization"]["optimal_prep_kg"] > 40

    bm = client.get("/api/benchmark")
    assert bm.status_code == 200
    assert len(bm.json()["leaderboard"]) == 3

    led = client.get("/api/ledger?day=Monday&limit=20")
    assert led.status_code == 200
    assert len(led.json()["rows"]) <= 20

    rep = client.get("/api/export?fmt=md")
    assert rep.status_code == 200
    assert "5-Fold Cross-Validation Leaderboard" in rep.text
