# WingsPay — Pan-African Payment Orchestration Prototype

**One API, One Africa**  
**Current release:** v4.5 airline-focused prototype — sandbox/catalogue only

> **Important:** WingsPay is not a live payment processor. It does not collect or send real funds, credit recipient accounts, issue airline tickets, or connect to external payment providers. All wallet balances, transfers, FX calculations and airline service payments are simulated.

## Implemented
- FastAPI backend and mobile-first Amharic/English interface.
- User registration, PBKDF2 password hashing, expiring bearer sessions and profile updates.
- ETB/USD demo wallet balances and transaction history.
- One Transfer screen with Wallet/Bank destination categories and provider dropdowns.
- Destination-country provider directory for pawaPay, Onafriq, SantimPay, PAPSS and Flutterwave. It is a catalogue only; it does not indicate live WingsPay access.
- Server-generated WingsPay transaction references for simulated transfers and airline-service payment records.
- Ethiopian Airlines service catalogue endpoint with service descriptions, required details and fulfilment dependency labels.
- Account-scoped transaction receipt endpoint; receipt clearly states that it is not proof of external settlement or ticket/service fulfilment.
- Receive Money screen with sandbox wallet ID; QR receiving is not active.
- Separate Ethiopian Airlines section: ticket quote/payment mock, Food & Beverage, Extra Baggage, Wi-Fi, Airport/Partner Services, Lounge, Travel Packages and onboard QR Scan & Pay simulation.
- Sandbox status labels and health endpoint that reports live payment/airline integrations as disabled.
- API-key display/authentication disabled in this prototype.

## Provider directory and endpoints
- `GET /api/v1/payment/providers` — authenticated provider catalogue.
- `GET /api/v1/payment/capabilities/{country_code}` — providers with an explicit country listing.
- `POST /api/v1/transfer` — simulated calculation only; no external payout.
- `GET /api/v1/airline/services` and `GET /api/v1/airline/services/catalog` — sandbox service catalogue.
- `POST /api/v1/airline/services/pay` — sandbox payment simulation.
- `GET /api/v1/transactions/{transaction_id}/receipt` — authenticated, owner-scoped prototype receipt.

Provider country coverage is deliberately conservative. An empty country-code list means no direct country-level availability is asserted by this catalogue. A provider's advertised network does not establish WingsPay merchant eligibility. Reconfirm country, method, collection/payout direction, settlement route, fees, merchant approval and regulator permissions with the provider and relevant regulator before implementation.

## Not implemented
- Real provider adapters or authenticated API calls for pawaPay, Onafriq, SantimPay, PAPSS, Flutterwave or banks/mobile-money operators.
- Real collections, payouts, wallet-to-wallet settlement or recipient crediting.
- Receive QR generation, signed payment intents, merchant QR or Scan & Pay settlement.
- Official Ethiopian Airlines booking/ticketing/NDC API; no ticket or airline service is issued.
- Live FX, multi-currency safeguarded ledger, refunds, reconciliation or settlement.
- Production KYC/AML, fraud monitoring, regulatory licensing and operational controls.

## Run locally
Python 3.10+ recommended.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python main.py
```
Open `http://127.0.0.1:8000`; API docs: `http://127.0.0.1:8000/docs`.

Run checks:
```bash
python -m py_compile main.py ui.py payment_providers.py test_main.py
pytest -q
```

## Environment
| Variable | Default | Purpose |
|---|---|---|
| `WINGSPAY_DB` | `wingspay_ledger.db` | SQLite path |
| `WINGSPAY_DEMO_MODE` | `1` | Sandbox balances and mock ticket flow |
| `PORT` | `8000` | HTTP port |

Legacy `KINFPAY_DB` and `KINFPAY_DEMO_MODE` names are accepted as fallback aliases. Setting demo mode to `0` does not activate live payment processing.

## Production work still required
1. Secure double-entry ledger, idempotency, concurrency-safe state transitions and immutable audit events.
2. Provider-specific adapters, merchant onboarding, live credentials, signed callbacks, reconciliation and refund handling.
3. Official airline integration and contractual approval.
4. KYC/AML, sanctions/fraud controls, consumer protection, data protection and applicable NBE/other-country regulatory permissions.
5. Secure secrets management, HTTPS, rate limiting, monitoring, backups and production database/deployment.

Never place private keys, API secrets or merchant credentials in source code or chat. Use a server-side secret manager after provider approval.
