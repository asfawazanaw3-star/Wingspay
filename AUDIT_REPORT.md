# WingsPay v4.6 — SantimPay Sandbox Integration and Verification Report

## Source baseline
This release continues from the deployed WingsPay v4.5 Airline Focused source. It preserves the airline service catalogue, ticket demo, wallet ledger, transaction receipts, provider directory, and existing UI structure.

## Added in v4.6
- SantimPay server-side adapter with ES256 request signing using a private PEM key held only in server environment variables.
- Sandbox-first hosted checkout endpoint and a new Add Money flow in the Receive screen.
- Payment-order persistence and customer-owned order status lookup.
- Callback signature verification using the separate SantimPay callback public key.
- Callback validation for merchant ID, order ID, currency and amount.
- Idempotent wallet crediting: the wallet is credited once only after a verified `COMPLETED` provider result; redirects alone never credit funds.
- Signed transaction-status polling to reconcile pending/timeout cases.
- Payout endpoint protected by a WingsPay administrator key and an explicit payout-enable flag; payout records are reconciled separately and do not debit a customer's wallet.
- Live mode locked unless an explicit server-side acknowledgement is configured.
- Updated `.env.example`, README and tests.

## Verification
- `python -m compileall -q .` passed.
- `pytest -q` passed: **20 tests passed**.
- Browser UI JavaScript syntax check (`node --check`) passed.
- Tests cover authentication, existing airline/wallet behavior, provider directory, receipts, missing SantimPay credentials, pending checkout persistence, callback idempotency, amount mismatch rejection, and payout access controls.

## Configuration required before an end-to-end provider test
- SantimPay sandbox merchant ID.
- SantimPay sandbox API private key PEM.
- SantimPay sandbox callback verification public key PEM.
- Public HTTPS deployment URL for the callback.
- For payout testing, separate SantimPay payout enablement and registered payout server IP address, plus WingsPay admin action key.

## Safety and limitations
- This is a sandbox integration. It does not move real money.
- No SantimPay merchant credentials were available in the source package, so an actual remote sandbox checkout was not executed in this build test.
- Payouts are disabled by default. They draw from the merchant's SantimPay balance, not an end-user wallet.
- Do not enable live mode until merchant approval, live credentials, callback verification key, HTTPS callback and operational controls are in place.
- Ethiopian Airlines ticketing and service fulfilment remain mock/demo until official airline integration access is granted.
