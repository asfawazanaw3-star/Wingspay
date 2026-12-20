# WingsPay — Pan-African Payment API (prototype)

**One API, multiple African payment networks.**

## Current stage

This release adds a provider directory and country capability lookup to the existing FastAPI prototype. It is **not a live payment processor**: no external provider credentials are configured, and no real funds are collected or sent. The old local demo wallet and airline mock remain sandbox functionality only.

## Architecture direction

WingsPay will own one API and a provider-adapter layer. Each provider adapter will be implemented and activated only after its API access, merchant agreement, country coverage, settlement path, compliance requirements and credentials have been confirmed.

Initial candidates:

- **pawaPay** — one integration for mobile-money collection and disbursement across its published African markets. Its published Ethiopia page lists Safaricom M-Pesa and Ethio telecom; pawaPay currently states cross-border settlements are unavailable for Ethiopia. Operator-level support must be checked for each transaction.
- **Onafriq** — broad African payment network with API-led partner integrations. Network reach is not a guarantee that every corridor or use case is open to a new merchant; sales and due diligence are required.
- **SantimPay** — Ethiopia-specific gateway candidate for local methods. Sandbox credentials and merchant onboarding are not configured yet; payouts need separate provider enablement.
- **PAPSS** — bank/authorized-provider settlement infrastructure, not a direct consumer wallet gateway.

## API endpoints added

Authenticated endpoints:

- `GET /api/v1/payment/providers` — provider catalogue.
- `GET /api/v1/payment/providers?country=ET` — providers with explicitly listed country coverage.
- `GET /api/v1/payment/capabilities/ET` — country capability shortlist.

The returned `live_money_enabled` field is always `false` in this release.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Open `http://127.0.0.1:8000/docs` for API documentation.

Run tests:

```bash
pytest -q
```

## Configuration

Copy `.env.example` to `.env` for reference. The application reads `WINGSPAY_DB`, `WINGSPAY_DEMO_MODE` and `PORT` as environment variables (legacy `WAHID_*` aliases are retained). Provider secrets shown in the example are placeholders only; do not put real secrets in source files, chat messages, or public repositories.

## Before live payments

1. Register the business and complete any applicable National Bank of Ethiopia/payment-service licensing or approved-partner requirements.
2. Obtain merchant approval from each provider and confirm country-by-country collection and payout rails.
3. Obtain sandbox credentials and complete provider certification/testing.
4. Implement signed callbacks, transaction-status verification, idempotency, reconciliation, refunds and chargeback handling.
5. Keep customer funds in an appropriately regulated settlement/ledger arrangement. Do not credit a WingsPay wallet merely because a browser redirects to a success page.
6. Enable live transactions only after legal, security, provider and operational sign-off.

## Project files

- `main.py` — FastAPI app and existing demo wallet/airline flows.
- `ui.py` — mobile web UI.
- `payment_providers.py` — provider capability catalogue.
- `test_main.py` — provider catalogue tests.
- `requirements.txt` — Python dependencies.
- `.env.example` — safe configuration template.
