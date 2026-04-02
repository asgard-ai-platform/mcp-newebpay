import os

# =============================================================================
# NewebPay Environment
# =============================================================================

NEWEBPAY_ENV = os.getenv("NEWEBPAY_ENV", "test")

BASE_URLS = {
    "test": "https://ccore.newebpay.com",
    "production": "https://core.newebpay.com",
}

# =============================================================================
# API Endpoints
# =============================================================================

ENDPOINTS = {
    # NDNF — Online Transaction (幕前支付)
    "mpg_gateway": "/MPG/mpg_gateway",             # NPA-F01 (frontend redirect)
    "trade_query": "/API/QueryTradeInfo",          # NPA-B02
    "cancel_auth": "/API/CreditCard/Cancel",       # NPA-B01
    "close_refund": "/API/CreditCard/Close",       # NPA-B031~34
    "ewallet_refund": "/API/CreditCard/Close",     # NPA-B06
    # NDNP — Recurring Payment (定期定額)
    "period_create": "/MPG/period",                # NPA-B05 (frontend redirect)
    "period_alter_status": "/MPG/period/AlterStatus",  # NPA-B051
    "period_alter_amt": "/MPG/period/AlterAmt",        # NPA-B052
}

# API versions (differ per API family)
NDNF_VERSION = "2.0"
NDNP_VERSION = "1.0"


def get_base_url() -> str:
    """Get base URL for current environment."""
    return BASE_URLS.get(NEWEBPAY_ENV, BASE_URLS["test"])


def get_url(endpoint_key: str) -> str:
    """Build full URL for an endpoint.

    Args:
        endpoint_key: Key from ENDPOINTS dict.

    Returns:
        Full URL string.

    Raises:
        KeyError: If endpoint_key not found in ENDPOINTS.
    """
    path = ENDPOINTS[endpoint_key]
    return f"{get_base_url()}{path}"
