"""NewebPay authentication — separate credentials for NDNF (payment) and NDNP (periodic).

Each credential set is independent. Only the set needed for the tools you use is required.
"""

import os


def get_ndnf_credentials() -> tuple[str, str, str]:
    """Get NDNF (online transaction) API credentials.

    Returns:
        Tuple of (merchant_id, hash_key, hash_iv).

    Raises:
        ValueError: If any required NDNF credential is missing.
    """
    merchant_id = os.getenv("NEWEBPAY_NDNF_MERCHANT_ID", "")
    hash_key = os.getenv("NEWEBPAY_NDNF_HASH_KEY", "")
    hash_iv = os.getenv("NEWEBPAY_NDNF_HASH_IV", "")

    if not all([merchant_id, hash_key, hash_iv]):
        missing = []
        if not merchant_id:
            missing.append("NEWEBPAY_NDNF_MERCHANT_ID")
        if not hash_key:
            missing.append("NEWEBPAY_NDNF_HASH_KEY")
        if not hash_iv:
            missing.append("NEWEBPAY_NDNF_HASH_IV")
        raise ValueError(
            f"Missing NDNF credentials: {', '.join(missing)}. "
            "These are required for payment tools (query, cancel, close/refund, e-wallet refund)."
        )

    return merchant_id, hash_key, hash_iv


def get_ndnp_credentials() -> tuple[str, str, str]:
    """Get NDNP (recurring payment) API credentials.

    Returns:
        Tuple of (merchant_id, hash_key, hash_iv).

    Raises:
        ValueError: If any required NDNP credential is missing.
    """
    merchant_id = os.getenv("NEWEBPAY_NDNP_MERCHANT_ID", "")
    hash_key = os.getenv("NEWEBPAY_NDNP_HASH_KEY", "")
    hash_iv = os.getenv("NEWEBPAY_NDNP_HASH_IV", "")

    if not all([merchant_id, hash_key, hash_iv]):
        missing = []
        if not merchant_id:
            missing.append("NEWEBPAY_NDNP_MERCHANT_ID")
        if not hash_key:
            missing.append("NEWEBPAY_NDNP_HASH_KEY")
        if not hash_iv:
            missing.append("NEWEBPAY_NDNP_HASH_IV")
        raise ValueError(
            f"Missing NDNP credentials: {', '.join(missing)}. "
            "These are required for recurring payment tools (alter status, alter content)."
        )

    return merchant_id, hash_key, hash_iv


def has_ndnf_credentials() -> bool:
    """Check if NDNF credentials are configured (without raising)."""
    return all([
        os.getenv("NEWEBPAY_NDNF_MERCHANT_ID"),
        os.getenv("NEWEBPAY_NDNF_HASH_KEY"),
        os.getenv("NEWEBPAY_NDNF_HASH_IV"),
    ])


def has_ndnp_credentials() -> bool:
    """Check if NDNP credentials are configured (without raising)."""
    return all([
        os.getenv("NEWEBPAY_NDNP_MERCHANT_ID"),
        os.getenv("NEWEBPAY_NDNP_HASH_KEY"),
        os.getenv("NEWEBPAY_NDNP_HASH_IV"),
    ])
