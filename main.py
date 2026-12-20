"""WingsPay v4.5 — airline-focused sandbox prototype with receipts and service catalogue."""
import hashlib, hmac, os, re, secrets, sqlite3, time, uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional

import uvicorn
from fastapi import FastAPI, Depends, Header, HTTPException, Request
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from ui import PAGE
from santimpay_gateway import SantimPayGateway

DB_PATH = os.getenv("WINGSPAY_DB", os.getenv("KINFPAY_DB", "wingspay_ledger.db"))     # on Render use a persistent disk or Postgres
DEMO = os.getenv("WINGSPAY_DEMO_MODE", os.getenv("KINFPAY_DEMO_MODE", "1")) == "1"        # sandbox money only; set 0 for production
SESSION_HOURS = 12
FEE_RATE, EAG_SHARE = Decimal("0.02"), Decimal("0.35")
# TODO: replace static rates with a live FX source before real money moves.
RATES = {"USD": Decimal(1), "EUR": Decimal("0.92"), "ETB": Decimal(125),
         "KES": Decimal(129), "NGN": Decimal(1550)}

app = FastAPI(title="WingsPay API", version="4.6.0",
              description="One API, One Africa — unified Pan-African payments")

# ---------- helpers ----------
def q2(x) -> Decimal: return Decimal(x).quantize(Decimal("0.01"), ROUND_HALF_UP)
def minor(x) -> int: return int(q2(x) * 100)
def now() -> str: return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
def sha(s: str) -> str: return hashlib.sha256(s.encode()).hexdigest()

def hash_pw(pw: str, salt: Optional[str] = None):
    salt = salt or secrets.token_hex(16)
    return salt, hashlib.pbkdf2_hmac("sha256", pw.encode(), bytes.fromhex(salt), 200_000).hex()

def connect():
    c = sqlite3.connect(DB_PATH, timeout=10, isolation_level=None)
    c.row_factory = sqlite3.Row
    return c

@contextmanager
def tx():
    """Atomic write transaction (prevents double-spend races)."""
    c = connect(); c.execute("BEGIN IMMEDIATE")
    try:
        yield c; c.execute("COMMIT")
    except BaseException:
        c.execute("ROLLBACK"); raise
    finally:
        c.close()

def init_db():
    c = connect()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS users(user_id TEXT PRIMARY KEY, full_name TEXT, username TEXT UNIQUE,
      contact TEXT, salt TEXT, pw_hash TEXT, api_key TEXT UNIQUE, etb INTEGER, usd INTEGER, created_at TEXT);
    CREATE TABLE IF NOT EXISTS sessions(token_hash TEXT PRIMARY KEY, username TEXT, expires_at TEXT);
    CREATE TABLE IF NOT EXISTS txs(transaction_id TEXT PRIMARY KEY, username TEXT, tx_type TEXT,
      recipient_name TEXT, destination_rail TEXT, sender_currency TEXT, receiver_currency TEXT,
      amount TEXT, total_fee TEXT, eag_share TEXT, wahid_share TEXT, delivered_amount TEXT,
      reference TEXT, timestamp TEXT, status TEXT);
    CREATE INDEX IF NOT EXISTS ix_tx_user ON txs(username);
    CREATE TABLE IF NOT EXISTS santimpay_orders(
      order_id TEXT PRIMARY KEY, username TEXT NOT NULL, order_type TEXT NOT NULL,
      amount TEXT NOT NULL, currency TEXT NOT NULL, reason TEXT NOT NULL,
      status TEXT NOT NULL, provider_txn_id TEXT, checkout_url TEXT,
      callback_json TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS santimpay_callback_events(
      txn_id TEXT NOT NULL, order_id TEXT NOT NULL, status TEXT NOT NULL,
      received_at TEXT NOT NULL, PRIMARY KEY(txn_id, status));
    """)
    c.close()

init_db()

# ---------- airline gateway (plug the real Ethiopian Airlines / NDC API in here) ----------
class MockGateway:
    """Sandbox only. Replace with the real EAG booking API once an agreement exists."""
    DEMO_BOOKINGS = {"DEMO01": {"route": "ADD-NBO", "fare_usd": Decimal("350.00")},
                     "DEMO02": {"route": "ADD-LOS", "fare_usd": Decimal("480.00")}}
    def quote(self, pnr: str):
        return self.DEMO_BOOKINGS.get(pnr.upper())
    def confirm(self, pnr: str, tx_id: str) -> bool:   # would call airline ticketing here
        return True

GATEWAY = MockGateway()

# ---------- models ----------
class Register(BaseModel):
    full_name: str = Field(min_length=2, max_length=80)
    username: str = Field(pattern=r"^[A-Za-z0-9_]{3,30}$")
    phone_or_email: str = Field(default="", max_length=80)
    password: str = Field(min_length=8, max_length=128)

class Login(BaseModel):
    username: str
    password: str

class Profile(BaseModel):
    full_name: str = Field(min_length=2, max_length=80)
    phone_or_email: str = Field(default="", max_length=80)

class TopUp(BaseModel):
    currency: str
    amount: Decimal = Field(gt=0, le=50000, decimal_places=2)
    source_channel: str = Field(default="Sandbox deposit", max_length=60)

class Transfer(BaseModel):
    recipient_name: str = Field(min_length=1, max_length=80)
    destination_rail: str = Field(default="M-Pesa Mobile Money", max_length=60)
    sender_currency: str
    receiver_currency: str
    amount: Decimal = Field(gt=0, le=1_000_000, decimal_places=2)

class AirlineServicePayment(BaseModel):
    service: str = Field(min_length=3, max_length=80)
    passenger_name: str = Field(min_length=2, max_length=80)
    flight_number: str = Field(min_length=2, max_length=12)
    currency: str
    amount: Decimal = Field(gt=0, le=50000, decimal_places=2)

class TicketPay(BaseModel):
    pnr: str = Field(min_length=5, max_length=8, pattern=r"^[A-Za-z0-9]+$")
    currency: str

# ---------- auth ----------
def pub(u) -> dict:
    # Never expose the account API credential through profile/login responses.
    return {"user_id": u["user_id"], "full_name": u["full_name"], "username": u["username"],
            "phone_or_email": u["contact"],
            "balance_etb": u["etb"] / 100, "balance_usd": u["usd"] / 100}

def current_user(authorization: Optional[str] = Header(None)):
    c = connect(); row = None
    try:
        if authorization and authorization.lower().startswith("bearer "):
            token = authorization[7:].strip()
            if token:
                row = c.execute("SELECT u.* FROM sessions s JOIN users u ON u.username=s.username "
                                "WHERE s.token_hash=? AND s.expires_at>?",
                                (sha(token), now())).fetchone()
    finally:
        c.close()
    if not row:
        raise HTTPException(401, "Authentication required.")
    return dict(row)

# ---------- African payment-provider directory (catalogue only) ----------
from payment_providers import provider_catalogue, providers_for_country

@app.get("/api/v1/payment/providers")
def payment_providers(country: Optional[str] = None, user=Depends(current_user)):
    items = providers_for_country(country) if country else provider_catalogue()
    return {"status": "catalogue_only", "live_money_enabled": False,
            "count": len(items), "providers": items}

@app.get("/api/v1/payment/capabilities/{country_code}")
def payment_capabilities(country_code: str, user=Depends(current_user)):
    code = country_code.upper().strip()
    items = providers_for_country(code)
    return {"country": code, "provider_count": len(items),
            "live_money_enabled": False, "providers": items,
            "note": "Catalogue only. Availability is subject to provider onboarding, country permissions, enabled rails and regulatory approval."}

def new_session(c, username: str) -> str:
    token = secrets.token_urlsafe(32)
    exp = (datetime.now(timezone.utc) + timedelta(hours=SESSION_HOURS)).strftime("%Y-%m-%d %H:%M:%S")
    c.execute("INSERT INTO sessions VALUES(?,?,?)", (sha(token), username, exp))
    return token

FAILS: dict = {}
def check_lock(u: str):
    n, t = FAILS.get(u, (0, 0.0))
    if n >= 5 and time.time() - t < 300:
        raise HTTPException(429, "Too many failed attempts. Try again in 5 minutes.")

@app.post("/api/v1/auth/register")
def register(r: Register):
    uname = r.username.lower()
    salt, h = hash_pw(r.password)
    start_etb, start_usd = (2_500_000, 20_000) if DEMO else (0, 0)   # sandbox starter funds
    with tx() as c:
        if c.execute("SELECT 1 FROM users WHERE username=?", (uname,)).fetchone():
            raise HTTPException(400, "Username already taken.")
        uid = f"WHD-{uuid.uuid4().hex[:6].upper()}"
        c.execute("INSERT INTO users VALUES(?,?,?,?,?,?,?,?,?,?)",
                  (uid, r.full_name.strip(), uname, r.phone_or_email.strip(), salt, h,
                   None, start_etb, start_usd, now()))
        token = new_session(c, uname)
        user = dict(c.execute("SELECT * FROM users WHERE username=?", (uname,)).fetchone())
    return {"status": "success", "token": token, "user": pub(user)}

@app.post("/api/v1/auth/login")
def login(r: Login):
    uname = r.username.lower().strip()
    check_lock(uname)
    with tx() as c:
        row = c.execute("SELECT * FROM users WHERE username=?", (uname,)).fetchone()
        ok = bool(row) and hmac.compare_digest(hash_pw(r.password, row["salt"])[1], row["pw_hash"])
        if not ok:
            n, t = FAILS.get(uname, (0, time.time()))
            FAILS[uname] = (n + 1, t)
            raise HTTPException(401, "Invalid username or password.")
        FAILS.pop(uname, None)
        token = new_session(c, uname)
    return {"status": "success", "token": token, "user": pub(dict(row))}

@app.post("/api/v1/auth/logout")
def logout(authorization: Optional[str] = Header(None), user=Depends(current_user)):
    if authorization:
        with tx() as c:
            c.execute("DELETE FROM sessions WHERE token_hash=?", (sha(authorization[7:].strip()),))
    return {"status": "signed_out"}

# ---------- ledger core ----------
def need_currency(cur: str) -> str:
    cur = cur.upper().strip()
    if cur not in RATES:
        raise HTTPException(400, f"Unsupported currency: {cur}")
    return cur

def debit(c, username: str, cur: str, amount: Decimal):
    col, need = ("etb", minor(amount)) if cur == "ETB" else ("usd", minor(amount / RATES[cur]))
    have = c.execute(f"SELECT {col} FROM users WHERE username=?", (username,)).fetchone()[0]
    if have < need:
        raise HTTPException(400, f"Insufficient {'ETB' if col == 'etb' else 'USD'} balance. Please add money.")
    c.execute(f"UPDATE users SET {col}={col}-? WHERE username=?", (need, username))

def record(c, username, typ, who, rail, src, dst, amount, fee, delivered, ref,
           prefix="WHD", status="success"):
    eag = q2(fee * EAG_SHARE)
    tid = f"{prefix}-{uuid.uuid4().hex[:8].upper()}"
    c.execute("INSERT INTO txs VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
              (tid, username, typ, who, rail, src, dst, str(amount), str(fee), str(eag),
               str(fee - eag), str(delivered), ref, now(), status))
    return tid, eag, fee - eag

def fresh_user(c, username):
    return pub(dict(c.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()))

def tx_rows(c, username, limit=100):
    return [dict(r) for r in c.execute(
        "SELECT * FROM txs WHERE username=? ORDER BY rowid DESC LIMIT ?", (username, limit))]

@app.get("/api/v1/me")
def me(user=Depends(current_user)):
    c = connect()
    try:
        return {"user": pub(user), "transactions": tx_rows(c, user["username"])}
    finally:
        c.close()

@app.post("/api/v1/me/profile")
def update_profile(p: Profile, user=Depends(current_user)):
    with tx() as c:
        c.execute("UPDATE users SET full_name=?, contact=? WHERE username=?",
                  (p.full_name.strip(), p.phone_or_email.strip(), user["username"]))
        return {"status": "updated", "user": fresh_user(c, user["username"])}

@app.post("/api/v1/wallet/topup")
def topup(r: TopUp, user=Depends(current_user)):
    if not DEMO:
        raise HTTPException(403, "Top-ups need a live payment-gateway integration (Telebirr/CBE/card).")
    cur = need_currency(r.currency)
    col, val = ("etb", minor(r.amount)) if cur == "ETB" else ("usd", minor(r.amount / RATES[cur]))
    with tx() as c:
        c.execute(f"UPDATE users SET {col}={col}+? WHERE username=?", (val, user["username"]))
        record(c, user["username"], "DEPOSIT", "Self Wallet", r.source_channel, cur, cur,
               r.amount, Decimal(0), r.amount, "TOPUP", "DEP")
        return {"status": "success", "sandbox": True,
                "message": "Demo credit only; no external funds were received.",
                "user": fresh_user(c, user["username"])}

@app.post("/api/v1/transfer")
def transfer(p: Transfer, user=Depends(current_user)):
    src, dst = need_currency(p.sender_currency), need_currency(p.receiver_currency)
    fee = q2(p.amount * FEE_RATE)
    rate = RATES[dst] / RATES[src]
    delivered = q2((p.amount - fee) * rate)
    reference = f"WPG-{datetime.now(timezone.utc):%Y%m%d}-{secrets.token_hex(3).upper()}"
    with tx() as c:
        debit(c, user["username"], src, p.amount)
        # No bank/mobile-money provider is connected yet. Record as simulation only.
        tid, eag, wingspay = record(c, user["username"], "TRANSFER", p.recipient_name,
                                 p.destination_rail, src, dst, p.amount, fee, delivered,
                                 reference, status="simulated")
        updated = fresh_user(c, user["username"])
    return {"status": "simulated", "sandbox": True,
            "message": "Calculation only. No funds were sent to a recipient or external payment rail.",
            "brand": "WingsPay", "transaction_id": tid,
            "reference": reference, "timestamp": now(),
            "sent_amount": f"{p.amount} {src}", "total_fee": f"{fee} {src}",
            "revenue_split": {"ethiopian_airlines_share": f"{eag} {src}", "wingspay_share": f"{wingspay} {src}"},
            "fx_rate_applied": float(rate.quantize(Decimal("0.000001"))),
            "delivered_amount": f"{delivered} {dst}", "updated_user": updated}

# ---------- Ethiopian Airlines ticket payments ----------
def price_ticket(pnr: str, cur: str):
    if not DEMO:
        raise HTTPException(503, "Airline ticketing is unavailable until the official Ethiopian Airlines integration is connected.")
    b = GATEWAY.quote(pnr)
    if not b:
        raise HTTPException(404, "Booking (PNR) not found.")
    fare = q2(b["fare_usd"] * RATES[cur]); fee = q2(fare * FEE_RATE)
    return b, fare, fee, fare + fee

@app.get("/api/v1/tickets/quote")
def ticket_quote(pnr: str, currency: str = "ETB", user=Depends(current_user)):
    cur = need_currency(currency)
    b, fare, fee, total = price_ticket(pnr, cur)
    return {"pnr": pnr.upper(), "route": b["route"], "currency": cur,
            "fare": str(fare), "fee": str(fee), "total": str(total), "sandbox": DEMO}

@app.post("/api/v1/tickets/pay")
def ticket_pay(p: TicketPay, user=Depends(current_user)):
    cur, pnr = need_currency(p.currency), p.pnr.upper()
    b, fare, fee, total = price_ticket(pnr, cur)
    with tx() as c:
        if c.execute("SELECT 1 FROM txs WHERE tx_type='TICKET' AND reference=? AND status='success'",
                     (pnr,)).fetchone():
            raise HTTPException(409, "This booking is already paid.")
        debit(c, user["username"], cur, total)
        tid, _, _ = record(c, user["username"], "TICKET", f"Ethiopian Airlines {b['route']}",
                           "Ethiopian Airlines", cur, "USD", total, fee, b["fare_usd"], pnr, "TKT")
        if not GATEWAY.confirm(pnr, tid):
            raise HTTPException(502, "Airline confirmation failed; payment rolled back.")
        updated = fresh_user(c, user["username"])
    return {"status": "success", "sandbox": True,
            "message": "Mock ticket-payment flow only; no airline ticket was issued.",
            "transaction_id": tid, "pnr": pnr, "route": b["route"],
            "paid": f"{total} {cur}", "fee": f"{fee} {cur}", "updated_user": updated}

AIRLINE_SERVICES = {
    "In-flight Food & Beverage", "Extra Baggage Payment", "In-flight Wi-Fi",
    "Airport Services / Partner Merchant", "Lounge Payment", "Travel Packages",
    "QR Scan & Pay — Onboard Cashier"
}

@app.get("/api/v1/airline/services")
def airline_services(user=Depends(current_user)):
    return {"airline": "Ethiopian Airlines", "services": sorted(AIRLINE_SERVICES),
            "sandbox": True, "integration_live": False}


AIRLINE_SERVICE_CATALOG = [
    {"id": "food_beverage", "name": "In-flight Food & Beverage",
     "description": "Pre-order or pay for eligible onboard meals and refreshments.",
     "required_details": ["passenger_name", "flight_number"], "fulfilment": "airline_confirmation_required"},
    {"id": "extra_baggage", "name": "Extra Baggage Payment",
     "description": "Request payment for additional baggage allowance.",
     "required_details": ["passenger_name", "flight_number", "booking_reference"], "fulfilment": "airline_confirmation_required"},
    {"id": "inflight_wifi", "name": "In-flight Wi-Fi",
     "description": "Pay for an eligible onboard connectivity package.",
     "required_details": ["passenger_name", "flight_number"], "fulfilment": "airline_confirmation_required"},
    {"id": "airport_partner", "name": "Airport Services / Partner Merchant",
     "description": "Pay participating airport or approved partner merchants.",
     "required_details": ["passenger_name", "flight_number", "merchant_id"], "fulfilment": "merchant_integration_required"},
    {"id": "lounge", "name": "Lounge Payment",
     "description": "Pay for lounge access where the passenger and airport are eligible.",
     "required_details": ["passenger_name", "flight_number", "airport"], "fulfilment": "airline_confirmation_required"},
    {"id": "travel_packages", "name": "Travel Packages",
     "description": "Purchase eligible travel add-ons and packages.",
     "required_details": ["passenger_name", "flight_number", "package_id"], "fulfilment": "airline_confirmation_required"},
    {"id": "onboard_qr", "name": "QR Scan & Pay — Onboard Cashier",
     "description": "Scan an approved onboard merchant QR and review the order before payment.",
     "required_details": ["flight_number", "merchant_id", "order_id"], "fulfilment": "merchant_qr_integration_required"},
]


@app.get("/api/v1/airline/services/catalog")
def airline_service_catalog(user=Depends(current_user)):
    return {"airline": "Ethiopian Airlines", "items": AIRLINE_SERVICE_CATALOG,
            "sandbox": True, "integration_live": False,
            "notice": "Catalogue preview only. Payment and service fulfilment require official airline or merchant integration."}

@app.post("/api/v1/airline/services/pay")
def pay_airline_service(p: AirlineServicePayment, user=Depends(current_user)):
    if p.service not in AIRLINE_SERVICES:
        raise HTTPException(400, "Unsupported airline service.")
    cur = need_currency(p.currency)
    fee = q2(p.amount * FEE_RATE)
    total = p.amount + fee
    reference = f"WPG-AIR-{datetime.now(timezone.utc):%Y%m%d}-{secrets.token_hex(3).upper()}"
    with tx() as c:
        debit(c, user["username"], cur, total)
        tid, _, _ = record(c, user["username"], "AIRLINE_SERVICE",
                           f"{p.service} — {p.passenger_name}", "Ethiopian Airlines",
                           cur, cur, total, fee, p.amount, reference,
                           prefix="AIR", status="simulated")
        updated = fresh_user(c, user["username"])
    return {"status": "simulated", "sandbox": True,
            "message": "Demo payment recorded only; airline service is not fulfilled without official integration.",
            "service": p.service, "flight_number": p.flight_number,
            "transaction_id": tid, "reference": reference,
            "paid": f"{total} {cur}", "fee": f"{fee} {cur}",
            "updated_user": updated}

@app.get("/api/v1/transactions")
def my_transactions(user=Depends(current_user)):
    c = connect()
    try:
        rows = tx_rows(c, user["username"], 500)
    finally:
        c.close()
    return {"brand": "WingsPay", "total_transactions": len(rows), "records": rows}


@app.get("/api/v1/transactions/{transaction_id}/receipt")
def transaction_receipt(transaction_id: str, user=Depends(current_user)):
    """Return a receipt only to the account that owns the transaction."""
    c = connect()
    try:
        row = c.execute(
            "SELECT * FROM txs WHERE transaction_id=? AND username=?",
            (transaction_id, user["username"])
        ).fetchone()
    finally:
        c.close()
    if not row:
        raise HTTPException(404, "Transaction not found.")
    item = dict(row)
    return {
        "brand": "WingsPay", "receipt_type": "sandbox_transaction_receipt",
        "transaction": item,
        "verification": {"status": item["status"], "reference": item["reference"],
                          "transaction_id": item["transaction_id"]},
        "notice": "This is a WingsPay prototype receipt. It is not proof of external settlement, ticket issuance, or airline service fulfilment."
    }

# ---------- SantimPay gateway integration (sandbox-first) ----------
from pydantic import AnyHttpUrl

class SantimPayCheckout(BaseModel):
    amount: Decimal = Field(gt=0, le=1000000, decimal_places=2)
    phone_number: str = Field(pattern=r"^\+251[0-9]{9}$")
    reason: str = Field(min_length=3, max_length=120)
    success_url: str
    failure_url: str
    cancel_url: str
    notify_url: str

class SantimPayPayout(BaseModel):
    amount: Decimal = Field(gt=0, le=1000000, decimal_places=2)
    reason: str = Field(min_length=3, max_length=120)
    payment_method: str = Field(min_length=2, max_length=50)
    receiver_account_number: str = Field(min_length=5, max_length=40)
    client_reference: str = Field(min_length=5, max_length=80)
    notify_url: str
    bank: Optional[str] = Field(default=None, max_length=80)
    receiver_phone_number: Optional[str] = Field(default=None, max_length=20)

SANTIMPAY = SantimPayGateway()

@app.get("/api/v1/payment/santimpay/config")
def santimpay_config(user=Depends(current_user)):
    return {"provider": "SantimPay", "environment": SANTIMPAY.environment,
            "configured": SANTIMPAY.configured,
            "checkout_enabled": SANTIMPAY.configured,
            "payout_enabled": SANTIMPAY.configured and os.getenv("SANTIMPAY_PAYOUTS_ENABLED", "0") == "1",
            "live_money_enabled": False,
            "note": "Sandbox checkout only until credentials are configured. Payouts require separate provider approval and server-side enablement."}

@app.post("/api/v1/payment/santimpay/checkout")
async def santimpay_checkout(p: SantimPayCheckout, user=Depends(current_user)):
    if p.amount < Decimal("5.00"):
        raise HTTPException(400, "SantimPay checkout minimum is 5 ETB.")
    if not SANTIMPAY.configured:
        raise HTTPException(503, "SantimPay sandbox credentials are not configured yet.")
    order_id = f"WPG-{uuid.uuid4().hex.upper()}"
    amount = str(q2(p.amount))
    def with_order(url: str) -> str:
        parts = urlsplit(url)
        query = dict(parse_qsl(parts.query, keep_blank_values=True))
        query["order_id"] = order_id
        return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(query), parts.fragment))
    with tx() as c:
        c.execute("INSERT INTO santimpay_orders VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                  (order_id, user["username"], "DEPOSIT", amount, "ETB", p.reason,
                   "CREATED", None, None, None, now(), now()))
    try:
        result = await SANTIMPAY.initiate_checkout(order_id, amount, p.reason,
            p.phone_number, with_order(p.success_url), with_order(p.failure_url),
            with_order(p.cancel_url), p.notify_url, "ETB")
    except HTTPException:
        with tx() as c:
            c.execute("UPDATE santimpay_orders SET status='INITIATION_FAILED', updated_at=? WHERE order_id=? AND status='CREATED'", (now(), order_id))
        raise
    checkout_url = result.get("url")
    if not checkout_url:
        raise HTTPException(502, "SantimPay did not return a checkout URL.")
    with tx() as c:
        c.execute("UPDATE santimpay_orders SET status='PENDING', checkout_url=?, updated_at=? WHERE order_id=?",
                  (checkout_url, now(), order_id))
    return {"status": "pending", "provider": "SantimPay", "environment": SANTIMPAY.environment,
            "order_id": order_id, "amount": f"{amount} ETB", "checkout_url": checkout_url,
            "message": "Payment started. Wallet credit is added only after a verified COMPLETED callback or status check."}

@app.get("/api/v1/payment/santimpay/orders/{order_id}")
async def santimpay_order_status(order_id: str, user=Depends(current_user)):
    c = connect()
    try:
        row = c.execute("SELECT * FROM santimpay_orders WHERE order_id=? AND username=?",
                        (order_id, user["username"])).fetchone()
    finally:
        c.close()
    if not row:
        raise HTTPException(404, "Payment order not found.")
    data = dict(row)
    if data["status"] not in {"COMPLETED", "FAILED", "CANCELLED", "INITIATION_FAILED"} and SANTIMPAY.configured:
        result = await SANTIMPAY.transaction_status(order_id)
        claims = result.get("data", result)
        status = claims.get("Status") or claims.get("status") or data["status"]
        if status in {"COMPLETED", "FAILED", "CANCELLED"}:
            apply_santimpay_result(claims)
        data["status"] = status
    return {"provider": "SantimPay", "order_id": order_id, "status": data["status"],
            "amount": f"{data['amount']} {data['currency']}",
            "checkout_url": data["checkout_url"], "sandbox": SANTIMPAY.environment == "sandbox"}

def apply_santimpay_result(claims: dict):
    order_id = str(claims.get("thirdPartyId") or claims.get("id") or "")
    txn_id = str(claims.get("txnId") or claims.get("santimPayTxnId") or "")
    status = str(claims.get("Status") or claims.get("status") or "UNKNOWN").upper()
    if not order_id or not txn_id:
        raise HTTPException(400, "Callback is missing transaction identifiers.")
    if status not in {"COMPLETED", "FAILED", "CANCELLED", "PENDING", "PENDING_APPROVAL", "PENDING_PAYMENT", "PENDING_INVOICE_PAYMENT", "MERCHANT_APPROVAL_REQUIRED"}:
        status = "UNKNOWN"
    with tx() as c:
        order = c.execute("SELECT * FROM santimpay_orders WHERE order_id=?", (order_id,)).fetchone()
        if not order:
            raise HTTPException(404, "WingsPay order not found for this callback.")
        if claims.get("currency") and claims.get("currency") != order["currency"]:
            raise HTTPException(400, "Callback currency does not match the WingsPay order.")
        if status == "COMPLETED":
            paid_total = (claims.get("amount") if order["order_type"] == "PAYOUT"
                          else (claims.get("totalAmount") or claims.get("amount")))
            if paid_total is None or q2(Decimal(str(paid_total))) != q2(Decimal(order["amount"])):
                raise HTTPException(400, "Callback amount does not match the WingsPay order.")
        # Do not let an out-of-order pending callback downgrade a final state.
        if order["status"] in {"COMPLETED", "FAILED", "CANCELLED"} and status not in {"COMPLETED", "FAILED", "CANCELLED"}:
            return
        inserted = c.execute("INSERT OR IGNORE INTO santimpay_callback_events VALUES(?,?,?,?)",
                             (txn_id, order_id, status, now())).rowcount
        if not inserted:
            return
        if status == "COMPLETED" and order["status"] != "COMPLETED":
            if order["order_type"] == "DEPOSIT":
                # Credit exactly once, only after signature + merchant + order verification.
                c.execute("UPDATE users SET etb=etb+? WHERE username=?",
                          (minor(Decimal(order["amount"])), order["username"]))
                record(c, order["username"], "DEPOSIT", "SantimPay Wallet Top-up",
                       "SantimPay", "ETB", "ETB", Decimal(order["amount"]), Decimal("0"),
                       Decimal(order["amount"]), order_id, prefix="DEP", status="success")
            elif order["order_type"] == "PAYOUT":
                record(c, order["username"], "PAYOUT", "SantimPay Payout",
                       "SantimPay", "ETB", "ETB", Decimal(order["amount"]), Decimal("0"),
                       Decimal(order["amount"]), order_id, prefix="PO", status="success")
        c.execute("UPDATE santimpay_orders SET status=?, provider_txn_id=?, callback_json=?, updated_at=? WHERE order_id=?",
                  (status, txn_id, __import__("json").dumps(claims, default=str), now(), order_id))

@app.post("/api/v1/payment/santimpay/callback")
async def santimpay_callback(request: Request, signed_token: Optional[str] = Header(None, alias="Signed-Token")):
    claims = SANTIMPAY.verify_callback(signed_token or "")
    # Body is intentionally not trusted: SantimPay signs the JWT claims, not the JSON body.
    apply_santimpay_result(claims)
    return {"status": "accepted"}

@app.post("/api/v1/payment/santimpay/payout")
async def santimpay_payout(p: SantimPayPayout, admin_key: Optional[str] = Header(None, alias="X-WingsPay-Admin-Key"), user=Depends(current_user)):
    expected = os.getenv("WINGSPAY_ADMIN_ACTION_KEY", "")
    if not expected or not admin_key or not hmac.compare_digest(admin_key, expected):
        raise HTTPException(403, "Payouts are restricted to an authorized WingsPay administrator.")
    if os.getenv("SANTIMPAY_PAYOUTS_ENABLED", "0") != "1":
        raise HTTPException(403, "Payouts are disabled. SantimPay must enable payout access for this merchant first.")
    payout_id = f"WPO-{uuid.uuid4().hex.upper()}"
    client_reference = f"WPG-{uuid.uuid4().hex.upper()}"
    amount = str(q2(p.amount))
    with tx() as c:
        c.execute("INSERT INTO santimpay_orders VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
            (payout_id, user["username"], "PAYOUT", amount, "ETB", p.reason,
             "CREATED", None, None, None, now(), now()))
    try:
        result = await SANTIMPAY.payout(payout_id, amount, p.reason,
            p.payment_method, p.receiver_account_number, client_reference,
            p.notify_url, p.bank, p.receiver_phone_number)
    except HTTPException:
        # A timeout/5xx may mean the provider received the request. Keep the ID for status reconciliation.
        with tx() as c:
            c.execute("UPDATE santimpay_orders SET status='SUBMISSION_UNKNOWN', updated_at=? WHERE order_id=?",
                      (now(), payout_id))
        raise
    with tx() as c:
        c.execute("UPDATE santimpay_orders SET status=?, provider_txn_id=?, callback_json=?, updated_at=? WHERE order_id=?",
            (str(result.get("status", "PENDING")).upper(), str(result.get("txnId") or ""),
             __import__("json").dumps(result, default=str), now(), payout_id))
    return {"status": result.get("status", "submitted"), "provider": "SantimPay",
            "payout_id": payout_id, "client_reference": client_reference,
            "provider_response": result,
            "message": "Payout submission is not proof of delivery. Verify the final provider status."}

@app.get("/health")
def health():
    try:
        c = connect()
        c.execute("SELECT 1").fetchone()
        c.close()
    except sqlite3.Error:
        raise HTTPException(503, "Database unavailable.")
    return {"status": "healthy", "brand": "WingsPay",
            "database": "connected", "demo_mode": DEMO,
            "payment_rails_live": False, "airline_integration_live": False,
            "santimpay_configured": SANTIMPAY.configured,
            "santimpay_environment": SANTIMPAY.environment}

@app.get("/", response_class=HTMLResponse)
def home():
    return PAGE

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "8000")))
