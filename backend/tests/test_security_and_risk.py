import os
import sys

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from main import app
from routers.auth import ensure_owner, get_current_user
from routers.risk_gate import composite_risk


def test_privileged_routes_require_authentication():
    client = TestClient(app)
    for path in ("/api/risk/held", "/api/audit/history", "/api/data/status", "/api/fraud/alerts"):
        assert client.get(path).status_code == 401


def test_traders_cannot_review():
    app.dependency_overrides[get_current_user] = lambda: {"id": "trader-1", "role": "trader"}
    try:
        assert TestClient(app).get("/api/risk/held").status_code == 403
    finally:
        app.dependency_overrides.clear()


def test_owner_check():
    ensure_owner({"id": "one", "role": "trader"}, "one")
    with pytest.raises(HTTPException) as exc:
        ensure_owner({"id": "one", "role": "trader"}, "two")
    assert exc.value.status_code == 403


def test_composite_risk_marks_missing_inputs():
    score, details = composite_risk({"m1_integrity": 100, "m3_fraud": 100})
    assert score == 80
    assert details["risk_level"] == "high"
    assert set(details["missing_modules"]) == {"m2_volatility", "m4_sustainability", "m5_portfolio"}
