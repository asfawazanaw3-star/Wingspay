# WingsPay — Pan-African Payment Orchestration Prototype

**One API, One Africa**  
**Current release:** v4.6 airline-focused prototype — SantimPay sandbox adapter

> **Important:** The new SantimPay adapter is sandbox-first and requires merchant test credentials before it can contact the provider. No real funds move in the default configuration. The existing cross-border transfer and airline-service flows remain simulations; the Ethiopian Airlines ticketing API is not connected.

## Implemented
- FastAPI backend and mobile-first Amharic/English interface.
- User registration, PBKDF2 password hashing, expiring bearer sessions and profile updates.
- ETB/USD demo wallet balances and transaction history.
- One Transfer screen with Wallet/Bank destination categories and provider dropdowns.
- Destination-country provider directory for pawaPay, Onafriq, SantimPay, PAPSS and Flutterwave. It is a catalogue only; it does not indicate live WingsPay access.
- Server-generated WingsPay transaction references for simulated transfers and airline-service payment records.
- Ethiopian Airlines service catalogue endpoint with service descriptions, required details and fulfilment dependency labels.
- Account-scoped transaction receipt endpoint; receipt clearly states that it is not proof of external settlement or ticket/service fulfilment.
- Receive Money screen with SantimPay hosted-checkout entry and order-status lookup; QR receiving is not active.
- Separate Ethiopian Airlines section: ticket quote/payment mock, Food & Beverage, Extra Baggage, Wi-Fi, Airport/Partner Services, Lounge, Travel Packages and onboard QR Scan & Pay simulation.
- Sandbox status labels and health endpoint that reports live payment/airline integrations as disabled.
- API-key display/authentication disabled in this prototype.

## Provider directory and endpoints
- `GET /api/v1/payment/providers` — authenticated provider catalogue.
- `GET /api/v1/payment/capabilities/{country_code}` — providers with an explicit country listing.
- `POST /api/v1/transfer` — simulated calculation only; no external recipient credit.
- `POST /api/v1/payment/santimpay/checkout` — create a hosted SantimPay checkout session.
- `GET /api/v1/payment/santimpay/orders/{order_id}` — owner-scoped order status and reconciliation.
- `POST /api/v1/payment/santimpay/callback` — signed callback verification and idempotent wallet credit.
- `POST /api/v1/payment/santimpay/payout` — restricted merchant-balance payout route; disabled by default.
- `GET /api/v1/airline/services` and `GET /api/v1/airline/services/catalog` — sandbox service catalogue.
- `POST /api/v1/airline/services/pay` — sandbox payment simulation.
- `GET /api/v1/transactions/{transaction_id}/receipt` — authenticated, owner-scoped prototype receipt.

Provider country coverage is deliberately conservative. An empty country-code list means no direct country-level availability is asserted by this catalogue. A provider's advertised network does not establish WingsPay merchant eligibility. Reconfirm country, method, collection/payout direction, settlement route, fees, merchant approval and regulator permissions with the provider and relevant regulator before implementation.

## Not implemented
- Real provider connections for pawaPay, Onafriq, PAPSS, Flutterwave or other banks/mobile-money operators. SantimPay has a sandbox adapter, but no credentials have been configured or remote checkout executed yet.
- Live collections or payouts; actual wallet-to-wallet and cross-border recipient settlement.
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
| `SANTIMPAY_ENV` | `sandbox` | SantimPay sandbox/live selector; live mode is additionally locked |
| `SANTIMPAY_MERCHANT_ID` | empty | SantimPay merchant ID |
| `SANTIMPAY_PRIVATE_KEY_PEM` | empty | Server-side ES256 API private key |
| `SANTIMPAY_CALLBACK_PUBLIC_KEY_PEM` | empty | Separate callback verification public key |
| `SANTIMPAY_PAYOUTS_ENABLED` | `0` | Must remain off until provider enables payouts |
| `WINGSPAY_ADMIN_ACTION_KEY` | empty | Server-side key for restricted payout action |

Legacy `KINFPAY_DB` and `KINFPAY_DEMO_MODE` names are accepted as fallback aliases. Setting demo mode to `0` does not activate live payment processing.

## Production work still required
1. Secure double-entry ledger, idempotency, concurrency-safe state transitions and immutable audit events.
2. Provider-specific adapters, merchant onboarding, live credentials, signed callbacks, reconciliation and refund handling.
3. Official airline integration and contractual approval.
4. KYC/AML, sanctions/fraud controls, consumer protection, data protection and applicable NBE/other-country regulatory permissions.
5. Secure secrets management, HTTPS, rate limiting, monitoring, backups and production database/deployment.

Never place private keys, API secrets or merchant credentials in source code or chat. Use a server-side secret manager after provider approval.

## SantimPay integration (sandbox-first)

WingsPay now includes a server-side SantimPay adapter for hosted checkout, signed callback verification, transaction-status lookup, and an administrator-restricted payout route. It defaults to the SantimPay sandbox and never credits a wallet from a browser redirect or an unverified callback.

### Configure sandbox credentials

Set these in your hosting provider's **server environment variables** (not in the browser, Git repository, or chat):

- `SANTIMPAY_ENV=sandbox`
- `SANTIMPAY_MERCHANT_ID` — sandbox merchant ID
- `SANTIMPAY_PRIVATE_KEY_PEM` — sandbox API private key PEM; preserve newlines or use `\\n`
- `SANTIMPAY_CALLBACK_PUBLIC_KEY_PEM` — sandbox callback verification public key PEM
- `SANTIMPAY_TIMEOUT_SECONDS=30`

Install dependencies from `requirements.txt`. The payment checkout endpoint is `POST /api/v1/payment/santimpay/checkout`; authenticated customers provide amount (ETB), phone, reason, and absolute success/failure/cancel/notify URLs. The API returns `checkout_url` and `order_id`. The notify URL must be public HTTPS in deployment.

Check a customer's own order at `GET /api/v1/payment/santimpay/orders/{order_id}`. The endpoint checks provider status when the order is not final. Wallet credit is posted only once after a valid ES256 callback (or a provider status response that has been checked through the signed API request), matching merchant, order, currency and amount.

### Payout controls

`POST /api/v1/payment/santimpay/payout` is protected by both a signed-in account and `X-WingsPay-Admin-Key`. Keep `WINGSPAY_ADMIN_ACTION_KEY` secret. Payouts are disabled unless `SANTIMPAY_PAYOUTS_ENABLED=1`; do not enable this until SantimPay has explicitly switched payout access on for the merchant and registered the payout server IP address. Payouts are paid from the merchant's SantimPay balance, not directly from a customer's WingsPay wallet.

### Live mode

Do not switch to live for a demo. Live mode requires `SANTIMPAY_ENV=live` plus the explicit server variable `SANTIMPAY_LIVE_ACK=I_UNDERSTAND_LIVE_MONEY`, live merchant credentials, callback public key, HTTPS callback URL, and provider approval. Never expose private keys to the UI.

### API references

- SantimPay developer guide: https://www.santimpay.com/docs/gateway/index.html
- Payments: https://www.santimpay.com/docs/gateway/payments.html
- Payouts: https://www.santimpay.com/docs/gateway/payouts.html
- Transaction status: https://www.santimpay.com/docs/gateway/transaction-status.html
- Webhooks: https://www.santimpay.com/docs/gateway/webhooks.html
