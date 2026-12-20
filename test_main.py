from payment_providers import provider_catalogue, providers_for_country


def test_provider_catalogue_has_multi_provider_architecture():
    ids = {p["id"] for p in provider_catalogue()}
    assert {"pawapay", "onafriq", "santimpay", "papss"}.issubset(ids)


def test_ethiopia_lists_pawapay_and_santimpay():
    ids = {p["id"] for p in providers_for_country("ET")}
    assert "pawapay" in ids
    assert "santimpay" in ids


def test_pawapay_ethiopia_cross_border_limitation_is_explicit():
    p = next(p for p in providers_for_country("ET") if p["id"] == "pawapay")
    assert p["ethiopia_cross_border_settlement"] is False


def test_country_lookup_is_case_insensitive():
    assert providers_for_country("et") == providers_for_country("ET")


def test_catalogue_returns_independent_objects():
    first = provider_catalogue()
    first[0]["name"] = "changed"
    assert provider_catalogue()[0]["name"] == "pawaPay"

# Small API smoke tests use an isolated temporary SQLite database.
def test_authenticated_api_exposes_provider_catalogue(monkeypatch, tmp_path):
    import os
    import importlib
    from fastapi.testclient import TestClient

    monkeypatch.setenv("WINGSPAY_DB", str(tmp_path / "api-test.db"))
    monkeypatch.setenv("WINGSPAY_DEMO_MODE", "1")
    import main
    importlib.reload(main)
    client = TestClient(main.app)

    assert client.get("/api/v1/payment/providers").status_code == 401
    reg = client.post("/api/v1/auth/register", json={
        "full_name": "Test User", "username": "wingspaytest", "phone_or_email": "",
        "password": "TestPassword123"
    })
    assert reg.status_code == 200
    headers = {"Authorization": "Bearer " + reg.json()["token"]}
    result = client.get("/api/v1/payment/providers", headers=headers)
    assert result.status_code == 200
    assert result.json()["live_money_enabled"] is False
    assert result.json()["count"] == 4


def test_api_et_country_capabilities_are_explicitly_sandbox(monkeypatch, tmp_path):
    import importlib
    from fastapi.testclient import TestClient

    monkeypatch.setenv("WINGSPAY_DB", str(tmp_path / "country-test.db"))
    monkeypatch.setenv("WINGSPAY_DEMO_MODE", "1")
    import main
    importlib.reload(main)
    client = TestClient(main.app)
    reg = client.post("/api/v1/auth/register", json={
        "full_name": "Test User", "username": "wingspaytest2", "phone_or_email": "",
        "password": "TestPassword123"
    })
    headers = {"Authorization": "Bearer " + reg.json()["token"]}
    result = client.get("/api/v1/payment/capabilities/ET", headers=headers)
    assert result.status_code == 200
    assert result.json()["live_money_enabled"] is False
    assert {p["id"] for p in result.json()["providers"]} == {"pawapay", "santimpay"}
