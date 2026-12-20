"""WingsPay provider directory. Catalogue only; not a live payment integration.
Country/operator coverage must be re-confirmed with providers and regulators before use.
"""
from copy import deepcopy

_PROVIDERS = [
    {
        "id": "pawapay", "name": "pawaPay", "role": "mobile_money_aggregator",
        "coverage_type": "published_operator_markets",
        "country_codes": ["BJ", "BF", "CM", "GH", "CI", "LR", "ML", "NG", "SN", "SL", "CG", "CD", "GA", "LS", "MW", "MZ", "ZM", "ZW", "ET", "KE", "RW", "SS", "TZ", "UG"],
        "directions": ["collect", "disburse"], "methods": ["mobile_money"],
        "ethiopia_operators": ["Safaricom M-Pesa", "Ethio telecom"],
        "ethiopia_cross_border_settlement": False,
        "integration_status": "not_connected",
        "onboarding": "business_due_diligence_and_provider_approval_required",
        "notes": "Operator-level capabilities differ. pawaPay states cross-border settlements are currently unavailable for Ethiopia.",
        "website": "https://www.pawapay.io/", "coverage_url": "https://www.pawapay.io/markets",
        "api_docs_url": "https://docs.pawapay.io/",
    },
    {
        "id": "onafriq", "name": "Onafriq", "role": "pan_african_payment_network",
        "coverage_type": "network_and_corridors", "country_codes": [],
        "directions": ["collect", "disburse", "cross_border"],
        "methods": ["mobile_money", "bank_transfer", "cash_pickup"],
        "integration_status": "sales_and_partner_onboarding_required",
        "onboarding": "enterprise_due_diligence_contract_and_corridor_confirmation_required",
        "notes": "Network reach is not a guarantee that every corridor or service is available to every merchant. No Ethiopia WingsPay corridor is confirmed here.",
        "website": "https://onafriq.com/", "contact_url": "https://onafriq.com/contact",
    },
    {
        "id": "santimpay", "name": "SantimPay", "role": "ethiopian_payment_gateway",
        "coverage_type": "country_specific_gateway", "country_codes": ["ET"],
        "directions": ["collect", "disburse"],
        "methods": ["telebirr", "cbe_birr", "mpesa", "bank_transfer", "card"],
        "integration_status": "sandbox_adapter_ready_credentials_required",
        "onboarding": "sandbox_credentials_required_live_merchant_approval_required",
        "notes": "WingsPay includes a sandbox checkout, signed callback and status adapter. No merchant credentials are configured. Payout access must be separately enabled by SantimPay.",
        "website": "https://www.santimpay.com/", "docs_url": "https://www.santimpay.com/docs/gateway/index.html",
    },
    {
        "id": "papss", "name": "PAPSS", "role": "pan_african_bank_settlement_infrastructure",
        "coverage_type": "participating_financial_institutions", "country_codes": [],
        "directions": ["cross_border_bank_settlement"],
        "methods": ["bank_transfer", "local_currency_settlement"],
        "integration_status": "bank_or_licensed_psp_partnership_required",
        "onboarding": "participating_bank_or_authorized_payment_provider_required",
        "notes": "PAPSS is settlement infrastructure, not a direct consumer wallet or universal merchant gateway. Ethiopia access must be confirmed with a participating institution.",
        "website": "https://papss.com/",
    },
    {
        "id": "flutterwave", "name": "Flutterwave", "role": "payment_gateway",
        "coverage_type": "country_and_method_availability_varies", "country_codes": [],
        "directions": ["collect", "disburse"],
        "methods": ["cards", "bank_transfer", "mobile_money"],
        "integration_status": "not_connected_country_eligibility_unconfirmed",
        "onboarding": "business_verification_and_country_specific_merchant_approval_required",
        "notes": "Availability varies by country, payment method and merchant eligibility. Ethiopia collections/payout availability for WingsPay is not confirmed.",
        "website": "https://flutterwave.com/", "docs_url": "https://developer.flutterwave.com/",
    },
]

def provider_catalogue():
    return deepcopy(_PROVIDERS)

def providers_for_country(country_code: str):
    code = country_code.upper().strip()
    return [deepcopy(p) for p in _PROVIDERS if code in p.get("country_codes", [])]
