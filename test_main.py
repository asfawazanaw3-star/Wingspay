import os, tempfile
os.environ["WINGSPAY_DB"] = os.path.join(tempfile.mkdtemp(), "t.db")
os.environ["WINGSPAY_DEMO_MODE"] = "1"
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def auth(name="tester"):
    r = client.post("/api/v1/auth/register", json={"full_name": "Test User", "username": name,
                    "password": "password123"})
    assert r.status_code == 200
    return {"Authorization": "Bearer " + r.json()["token"]}

def test_health():
    assert client.get("/health").json()["status"] == "healthy"

def test_auth_required():
    assert client.post("/api/v1/transfer", json={}).status_code == 401
    assert client.get("/api/v1/transactions").status_code == 401

def test_transfer_math_and_balance():
    h = auth("alice")
    r = client.post("/api/v1/transfer", headers=h, json={"recipient_name": "Bob", "sender_currency": "ETB",
        "receiver_currency": "KES", "amount": "5000"})
    assert r.status_code == 200
    assert r.json()["status"] == "simulated"
    assert r.json()["sandbox"] is True
    assert "No funds were sent" in r.json()["message"]
    assert r.json()["delivered_amount"] == "5056.80 KES"      # calculated only; not delivered
    assert r.json()["reference"].startswith("WPG-")
    assert len(r.json()["reference"]) >= 18
    assert r.json()["updated_user"]["balance_etb"] == 20000.0

def test_insufficient_balance():
    h = auth("bob")
    r = client.post("/api/v1/transfer", headers=h, json={"recipient_name": "Bob", "sender_currency": "ETB",
        "receiver_currency": "USD", "amount": "999999"})
    assert r.status_code == 400

def test_ticket_flow():
    h = auth("carol")
    client.post("/api/v1/wallet/topup", headers=h, json={"currency": "USD", "amount": "500"})
    assert client.get("/api/v1/tickets/quote?pnr=NOPE12", headers=h).status_code == 404
    r = client.post("/api/v1/tickets/pay", headers=h, json={"pnr": "demo01", "currency": "USD"})
    assert r.status_code == 200 and r.json()["paid"] == "357.00 USD"
    assert r.json()["sandbox"] is True
    assert "no airline ticket was issued" in r.json()["message"]
    assert r.json()["updated_user"].get("api_key") is None
    assert client.post("/api/v1/tickets/pay", headers=h, json={"pnr": "DEMO01", "currency": "USD"}).status_code == 409


def test_profile_does_not_expose_api_secret():
    h = auth("secretcheck")
    profile = client.get("/api/v1/me", headers=h).json()["user"]
    assert "api_key" not in profile


def test_health_reports_sandbox_integrations():
    data = client.get("/health").json()
    assert data["payment_rails_live"] is False
    assert data["airline_integration_live"] is False


def test_airline_service_payment_generates_reference():
    h = auth("airlineuser")
    r = client.post("/api/v1/airline/services/pay", headers=h, json={
        "service": "In-flight Wi-Fi", "passenger_name": "Test Passenger",
        "flight_number": "ET302", "currency": "ETB", "amount": "250"
    })
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "simulated"
    assert data["reference"].startswith("WPG-AIR-")
    assert "not fulfilled" in data["message"]


def test_airline_services_catalog():
    h = auth("cataloguser")
    data = client.get("/api/v1/airline/services", headers=h).json()
    assert "In-flight Food & Beverage" in data["services"]
    assert "Extra Baggage Payment" in data["services"]


def test_provider_catalogue_contains_core_networks():
    h = auth("provider_catalogue")
    r = client.get("/api/v1/payment/providers", headers=h)
    assert r.status_code == 200
    data = r.json()
    assert data["live_money_enabled"] is False
    ids = {p["id"] for p in data["providers"]}
    assert {"pawapay", "onafriq", "santimpay", "papss", "flutterwave"} <= ids


def test_ethiopia_provider_capabilities_are_not_live():
    h = auth("provider_et")
    r = client.get("/api/v1/payment/capabilities/ET", headers=h)
    assert r.status_code == 200
    data = r.json()
    assert data["country"] == "ET"
    assert data["live_money_enabled"] is False
    ids = {p["id"] for p in data["providers"]}
    assert ids == {"pawapay", "santimpay"}


def test_provider_catalogue_requires_authentication():
    assert client.get("/api/v1/payment/providers").status_code == 401


def test_airline_service_catalog_is_explicitly_sandbox():
    h = auth("catalogdetail")
    r = client.get("/api/v1/airline/services/catalog", headers=h)
    assert r.status_code == 200
    data = r.json()
    assert data["integration_live"] is False
    assert {x["id"] for x in data["items"]} >= {"food_beverage", "extra_baggage", "inflight_wifi", "onboard_qr"}


def test_receipt_is_owner_scoped_and_disclaims_external_settlement():
    owner = auth("receiptowner")
    payment = client.post("/api/v1/airline/services/pay", headers=owner, json={
        "service": "In-flight Wi-Fi", "passenger_name": "Receipt User",
        "flight_number": "ET302", "currency": "ETB", "amount": "100"
    })
    assert payment.status_code == 200
    tid = payment.json()["transaction_id"]
    receipt = client.get(f"/api/v1/transactions/{tid}/receipt", headers=owner)
    assert receipt.status_code == 200
    assert receipt.json()["receipt_type"] == "sandbox_transaction_receipt"
    assert "not proof of external settlement" in receipt.json()["notice"]
    other = auth("receiptother")
    assert client.get(f"/api/v1/transactions/{tid}/receipt", headers=other).status_code == 404
