# WingsPay — Code Review and Change Report

## Files reviewed
`main.py`, `ui.py`, `test_main.py`, `requirements.txt`, and `README.md`.

## Changes in this revision
- Consolidated Send and Bank entry points into one Transfer flow with Wallet/Bank category selection and provider dropdowns.
- Removed the user-entered reference field. The backend generates a unique WingsPay reference only when it records a transfer or airline-service payment.
- Added a separate Ethiopian Airlines services screen and sandbox payment endpoint for food and beverage, extra baggage, in-flight Wi-Fi, airport/partner services, lounge, travel packages and onboard QR cashier simulation.
- Updated the mobile UI to a restrained navy, muted-gold and light-neutral corporate palette.
- Removed the fake top-up action from the main UI. The sandbox top-up endpoint remains documented as a developer/test endpoint only.
- Added a Receive Money screen that displays the sandbox wallet ID and clearly states that QR receiving is not active yet.
- Removed API-key display from the profile and removed API-key authentication from the current prototype. Profile responses no longer expose an API secret; secure developer-key issuance must be designed before this feature is restored.
- Changed transfer responses and transaction records to `simulated`; responses explicitly say no recipient or external payment rail received funds. The prototype still changes its demo balance to allow flow testing.
- Restricted mock airline quote/payment to demo mode and made the ticket-payment response explicitly state that no airline ticket was issued.
- Improved `/health` to test the database connection and report that live payment and airline integrations are not connected.
- Rewrote README to distinguish implemented prototype behavior from proposed features and production requirements.
- Updated dependency minimums and expanded regression tests.

## Test results
- `python -m py_compile main.py ui.py test_main.py` — passed.
- `pytest -q` — 9 passed.

## Important findings still requiring engineering work
1. The current balance model is not a double-entry ledger. It uses mutable ETB/USD balance columns.
2. Transfers are simulations. The demo balance is debited for flow testing, but no recipient wallet is credited and no provider is contacted.
3. QR receive, Scan & Pay, wallet-to-wallet settlement, merchant payments, and bank/mobile-money settlement are not implemented.
4. The airline gateway is a mock. No Ethiopian Airlines booking/ticketing/NDC API is connected and no ticket is issued.
5. FX rates are static demonstration values; ETB/USD are the only stored balance buckets.
6. Login lockout is process-memory based and will not be reliable across restarts or multiple server instances.
7. Ticket confirmation is synchronous mock behavior inside the database transaction. A real integration needs an idempotent payment state machine and outbox/saga flow; do not make network calls while holding a DB transaction.
8. SQLite is suitable only for this local prototype. Production needs a managed database, immutable ledger, idempotency, reconciliation, audit logging, rate limiting, MFA, KYC/AML and operational controls.
9. Licensing, official partner contracts, data-protection review and market-specific regulatory approval are required before live payment processing.

## Scope statement
This is an improved demonstration prototype, not a production-ready fintech system. Do not deploy it to accept real customer money or represent its simulated transactions as settled payments.
