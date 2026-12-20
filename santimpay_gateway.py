"""SantimPay gateway adapter (sandbox-first). Private keys stay server-side."""
import os, time
from typing import Any
import httpx
import jwt
from fastapi import HTTPException

SANDBOX_URL = "https://sandbox.santimpay.com/api/v1/gateway"
LIVE_URL = "https://services.santimpay.com/api/v1/gateway"

class SantimPayConfigError(RuntimeError):
    pass

class SantimPayGateway:
    def __init__(self):
        self.environment = os.getenv("SANTIMPAY_ENV", "sandbox").lower()
        if self.environment not in {"sandbox", "live"}:
            raise SantimPayConfigError("SANTIMPAY_ENV must be sandbox or live")
        self.base_url = LIVE_URL if self.environment == "live" else SANDBOX_URL
        self.merchant_id = os.getenv("SANTIMPAY_MERCHANT_ID", "").strip()
        self.private_key = os.getenv("SANTIMPAY_PRIVATE_KEY_PEM", "").replace("\\n", "\n")
        self.callback_public_key = os.getenv("SANTIMPAY_CALLBACK_PUBLIC_KEY_PEM", "").replace("\\n", "\n")
        self.timeout = float(os.getenv("SANTIMPAY_TIMEOUT_SECONDS", "30"))

    @property
    def configured(self):
        return bool(self.merchant_id and self.private_key)

    def _require(self):
        if not self.configured:
            raise HTTPException(503, "SantimPay credentials are not configured. Add merchant ID and private key to server environment variables.")
        if self.environment == "live" and os.getenv("SANTIMPAY_LIVE_ACK", "") != "I_UNDERSTAND_LIVE_MONEY":
            raise HTTPException(403, "Live mode is locked. Explicit server-side acknowledgement is required.")

    def sign(self, claims: dict) -> str:
        self._require()
        try:
            return jwt.encode(claims, self.private_key, algorithm="ES256")
        except Exception as exc:
            raise HTTPException(503, f"SantimPay signing key is invalid: {type(exc).__name__}")

    async def post(self, route: str, body: dict) -> dict:
        self._require()
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(f"{self.base_url}/{route}", json=body,
                                             headers={"Content-Type": "application/json"})
            try:
                data = response.json()
            except ValueError:
                data = {"message": "Non-JSON response from payment provider"}
            if response.status_code >= 400:
                reason = data.get("reason") or data.get("Reason") or data.get("message") or f"HTTP {response.status_code}"
                raise HTTPException(502, f"SantimPay rejected the request: {reason}")
            if not isinstance(data, dict):
                raise HTTPException(502, "Unexpected response from SantimPay")
            return data
        except httpx.TimeoutException:
            raise HTTPException(504, "SantimPay request timed out. Check transaction status before retrying; do not submit a duplicate payment.")
        except httpx.HTTPError as exc:
            raise HTTPException(502, f"SantimPay network error: {type(exc).__name__}")

    async def initiate_checkout(self, order_id: str, amount: str, reason: str,
                                phone: str, success_url: str, failure_url: str,
                                cancel_url: str, notify_url: str, currency: str = "ETB") -> dict:
        self._require()
        body = {"id": order_id, "amount": amount, "reason": reason,
                "merchantId": self.merchant_id, "phoneNumber": phone,
                "successRedirectUrl": success_url, "failureRedirectUrl": failure_url,
                "cancelRedirectUrl": cancel_url, "notifyUrl": notify_url,
                "currency": currency}
        body["signedToken"] = self.sign({"merchantId": self.merchant_id, "amount": amount,
                                         "paymentReason": reason, "generated": int(time.time())})
        return await self.post("initiate-payment", body)

    async def payout(self, payout_id: str, amount: str, reason: str, method: str,
                     receiver_account: str, client_reference: str, notify_url: str,
                     bank: str | None = None, receiver_phone: str | None = None) -> dict:
        self._require()
        now = int(time.time())
        body: dict[str, Any] = {"id": payout_id, "clientReference": client_reference,
            "merchantId": self.merchant_id, "amount": amount, "reason": reason,
            "receiverAccountNumber": receiver_account, "paymentMethod": method,
            "notifyUrl": notify_url}
        claims: dict[str, Any] = {"ver": 2, "merchantId": self.merchant_id,
            "amount": amount, "paymentReason": reason, "id": payout_id,
            "receiverAccountNumber": receiver_account, "paymentMethod": method,
            "notifyUrl": notify_url, "iat": now, "exp": now + 120}
        if bank:
            body["bank"] = bank; claims["bank"] = bank
        if receiver_phone:
            body["receiverPhoneNumber"] = receiver_phone; claims["receiverPhoneNumber"] = receiver_phone
        body["signedToken"] = self.sign(claims)
        return await self.post("payout-transfer", body)

    async def transaction_status(self, order_id: str) -> dict:
        self._require()
        body = {"id": order_id, "merchantId": self.merchant_id, "fullParams": True}
        body["signedToken"] = self.sign({"id": order_id, "merId": self.merchant_id,
                                         "exp": int(time.time()) + 300})
        return await self.post("fetch-transaction-status", body)

    def verify_callback(self, signed_token: str) -> dict:
        if not self.merchant_id or not self.callback_public_key:
            raise HTTPException(503, "SantimPay callback verification key is not configured.")
        if not signed_token:
            raise HTTPException(401, "Missing Signed-Token callback header.")
        try:
            claims = jwt.decode(signed_token, self.callback_public_key,
                algorithms=["ES256"], options={"verify_aud": False, "verify_iat": False,
                "verify_exp": False, "verify_nbf": False})
        except Exception:
            raise HTTPException(401, "Invalid SantimPay callback signature.")
        if claims.get("merId") != self.merchant_id:
            raise HTTPException(401, "Callback merchant ID mismatch.")
        return claims
