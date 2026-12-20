"""Provider directory for WingsPay.

This is a capability catalogue, not a live payment integration. Country and
operator coverage is sourced from provider-published information and must be
reconfirmed during merchant onboarding before enabling any rail.
"""
from copy import deepcopy

_PROVIDERS = [
    {
        "id": "pawapay",
        "name": "pawaPay",
        "role": "mobile_money_aggregator",
        "coverage_type": "published_operator_markets",
        "country_codes": ["BJ", "BF", "CM", "GH", "CI", "LR", "ML", "NG", "SN", "SL", "CG", "CD", "GA", "LS", "MW", "MZ", "ZM", "ZW", "ET", "KE", "RW", "SS", "TZ", "UG"],
        "directions": ["collect", "disburse"],
        "methods": ["mobile_money"],
        "ethiopia_operators": ["Safaricom M-Pesa", "Ethio telecom"],
        "ethiopia_cross_border_settlement": False,
        "integration_status": "not_connected",
        "onboarding": "business_due_diligence_and_provider_approval_required",
        "notes": "Operator-level capabilities differ. pawaPay states that cross-border settlements are currently unavailable for Ethiopia.",
        "website": "https://www.pawapay.io/",
        "coverage_url": "https://www.pawapay.io/markets",
    },
    {
        "id": "onafriq",
        "name": "Onafriq",
        "role": "pan_african_payment_network",
        "coverage_type": "network_and_corridors",
        "published_network_markets": 43,
        "published_live_markets": 34,
        "country_codes": [],
        "directions": ["collect", "disburse", "cross_border"],
        "methods": ["mobile_money", "bank_transfer", "cash_pickup"],
        "integration_status": "sales_and_partner_onboarding_required",
        "onboarding": "enterprise_due_diligence_contract_and_corridor_confirmation_required",
        "notes": "Network reach is not a guarantee that every corridor or service is available to every merchant.",
        "website": "https://onafriq.com/",
        "contact_url": "https://onafriq.com/contact",
    },
    {
        "id": "santimpay",
        "name": "SantimPay",
        "role": "ethiopian_payment_gateway",
        "coverage_type": "country_specific_gateway",
        "country_codes": ["ET"],
        "directions": ["collect", "disburse"],
        "methods": ["telebirr", "cbe_birr", "mpesa", "bank_transfer", "card"],
        "integration_status": "sandbox_planned_credentials_missing",
        "onboarding": "merchant_account_business_documents_and_live_approval_required",
        "notes": "Payout access must be separately enabled by SantimPay. No merchant account is currently configured.",
        "website": "https://www.santimpay.com/",
        "docs_url": "https://www.santimpay.com/docs/gateway/index.html",
    },
    {
        "id": "papss",
        "name": "PAPSS",
        "role": "pan_african_bank_settlement_infrastructure",
        "coverage_type": "participating_financial_institutions",
        "country_codes": [],
        "directions": ["cross_border_bank_settlement"],
        "methods": ["bank_transfer", "local_currency_settlement"],
        "integration_status": "bank_or_licensed_psp_partnership_required",
        "onboarding": "participating_bank_or_authorized_payment_provider_required",
        "notes": "PAPSS is settlement infrastructure, not a direct consumer wallet or universal merchant gateway.",
        "website": "https://papss.com/",
    },
]


def provider_catalogue():
    return deepcopy(_PROVIDERS)


def providers_for_country(country_code: str):
    code = country_code.upper().strip()
    return [deepcopy(p) for p in _PROVIDERS if code in p.get("country_codes", [])]
