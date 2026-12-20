# WingsPay — Pan-African Payment Orchestration Prototype

**One API, One Africa**  
**Challenge concept:** Ethiopian Airlines Group / KAMA Startup Program  
**Current release:** v4.2 prototype — sandbox only

> **Important:** This repository is a demonstration prototype. It does not move real money, issue airline tickets, connect to banks/mobile-money providers, or perform live foreign-exchange conversion. All displayed rates and airline bookings are simulated. Do not use it with real customer funds or credentials.

## Product direction
WingsPay is intended to simplify payment experiences for airline customers, travellers and merchants across African markets. The proposed product includes airline ticket payments, travel add-ons, wallet transfers, merchant QR payments, bank/mobile-money integrations, multi-currency support, receipts and transaction history.

## What is implemented now
- FastAPI REST API and mobile-first web interface.
- User registration, password hashing and expiring bearer sessions.
- ETB and USD demonstration balances.
- Sandbox-only wallet top-up endpoint (not shown as a live deposit in the UI).
- One Transfer screen with Wallet/Bank provider categories and provider dropdowns.
- Server-generated unique transaction references (no user-entered reference).
- Ethiopian Airlines service-payment sandbox flow for food and beverage, extra baggage, in-flight Wi-Fi, airport/partner services, lounge, travel packages and onboard QR cashier simulation.
- FX calculation preview and simulated transfer record. The recipient is **not** credited and no external rail is contacted.
- Mock airline booking quote/payment flow using `DEMO01` and `DEMO02`; no real ticket is issued.
- Airline service-payment endpoint records sandbox requests; it does not fulfil the service.
- Transaction history and basic automated tests.
- API credentials are not returned in profile responses; API-key authentication is disabled until secure developer-key issuance and rotation are implemented.

## Not implemented yet
- Wallet-to-wallet settlement and recipient crediting.
- Receive-money QR generation, signed payment intents and Scan & Pay.
- Real bank, Telebirr, M-Pesa, MTN MoMo, card or SEPA integrations.
- Ethiopian Airlines booking/ticketing API or NDC integration.
- Live FX quotes, multi-currency safeguarded balances, merchant settlement, refunds and reconciliation.
- KYC/AML workflows, transaction monitoring, production-grade audit trails and regulatory approvals.

## Project files
| File | Purpose |
|---|---|
| `main.py` | FastAPI API, sandbox wallet logic, authentication and mock ticket flow |
| `ui.py` | Mobile web interface |
| `test_main.py` | API regression tests |
| `requirements.txt` | Python dependencies |

## Run locally
Use Python 3.10 or later.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Open `http://127.0.0.1:8000`. API documentation: `http://127.0.0.1:8000/docs`.

Run tests:

```bash
pytest -q
```

## Environment variables
| Variable | Default | Purpose |
|---|---|---|
| `KINFPAY_DB` | `wingspay_ledger.db` | SQLite database path for local development |
| `KINFPAY_DEMO_MODE` | `1` | Enables demo balances, top-ups and mock ticket flow |
| `PORT` | `8000` | Local/server port |

Keep `KINFPAY_DEMO_MODE=1` for demonstrations. Setting it to `0` disables the mock ticket quote/payment and sandbox top-up endpoints; it does **not** turn the app into a live payment service.

## API overview
- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/logout`
- `GET /api/v1/me`
- `POST /api/v1/me/profile`
- `POST /api/v1/wallet/topup` — sandbox only
- `POST /api/v1/transfer` — records a simulated calculation and generates a reference; no payout
- `GET /api/v1/airline/services`
- `POST /api/v1/airline/services/pay` — sandbox-only service payment request
- `GET /api/v1/tickets/quote`
- `POST /api/v1/tickets/pay` — mock sandbox only
- `GET /api/v1/transactions`
- `GET /health`

Authenticated endpoints use `Authorization: Bearer <session_token>`.

## Security and production-readiness work required
1. Replace mutable demo balances with an immutable double-entry ledger using integer minor units and database constraints.
2. Implement idempotency keys, concurrency-safe payment state transitions, reconciliation and immutable audit events.
3. Integrate official airline and licensed payment-provider APIs using signed webhooks, timeouts, retries and an outbox/saga workflow. Never hold a database transaction open during an external network request.
4. Implement secure developer credentials (hashed at rest, one-time display, scoped permissions, expiry, rotation and revocation) before enabling API-key access.
5. Add persistent rate limiting, MFA/account recovery, KYC/AML, sanctions/fraud controls, operational monitoring, backups and incident response.
6. Move to PostgreSQL and a managed secrets system; pin and scan dependencies; configure HTTPS, secure headers and deployment controls.
7. Complete applicable National Bank of Ethiopia and other market-specific licensing, data-protection and partner approvals before handling real funds.

## Commercial model note
The prototype contains a configurable fee illustration. Any revenue share with Ethiopian Airlines Group or another partner is only a proposal until commercially agreed and documented. No fee or revenue split should be represented as approved.
