#!/usr/bin/env python3
"""Test NewebPay API connection by verifying configured credential sets and encryption.

Only tests credential sets that are configured. At least one set must be present.

Usage:
    python scripts/auth/test_connection.py
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from auth.newebpay import (
    get_ndnf_credentials, get_ndnp_credentials,
    has_ndnf_credentials, has_ndnp_credentials,
)
from connectors.newebpay_client import aes_encrypt, aes_decrypt
from config.settings import get_base_url, NEWEBPAY_ENV


def test_credentials(label: str, get_creds_fn):
    """Test a credential set: check env vars + AES roundtrip."""
    print(f"\n--- {label} ---")

    print(f"  1. Checking credentials...")
    try:
        merchant_id, hash_key, hash_iv = get_creds_fn()
        print(f"     Merchant ID: {merchant_id}")
        print(f"     Hash Key:    {hash_key[:4]}...{hash_key[-4:]}")
        print(f"     Hash IV:     {hash_iv[:4]}...{hash_iv[-4:]}")
        print(f"     PASS")
    except ValueError as e:
        print(f"     FAIL: {e}")
        return False

    print(f"  2. Testing AES encrypt/decrypt roundtrip...")
    test_data = f"MerchantID={merchant_id}&Amt=100&ItemDesc=test"
    try:
        encrypted = aes_encrypt(test_data, hash_key, hash_iv)
        decrypted = aes_decrypt(encrypted, hash_key, hash_iv)
        assert decrypted == test_data, f"Mismatch: {decrypted} != {test_data}"
        print(f"     Encrypted: {encrypted[:40]}...")
        print(f"     Decrypted: {decrypted}")
        print(f"     PASS")
    except Exception as e:
        print(f"     FAIL: {e}")
        return False

    return True


def main():
    print("=" * 50)
    print("NewebPay Connection Test")
    print("=" * 50)

    print(f"\nEnvironment: {NEWEBPAY_ENV}")
    print(f"Base URL:    {get_base_url()}")

    ndnf_configured = has_ndnf_credentials()
    ndnp_configured = has_ndnp_credentials()

    if not ndnf_configured and not ndnp_configured:
        print("\nFAIL: No credentials configured.")
        print("Set at least one group in .env:")
        print("  NDNF: NEWEBPAY_NDNF_MERCHANT_ID, NEWEBPAY_NDNF_HASH_KEY, NEWEBPAY_NDNF_HASH_IV")
        print("  NDNP: NEWEBPAY_NDNP_MERCHANT_ID, NEWEBPAY_NDNP_HASH_KEY, NEWEBPAY_NDNP_HASH_IV")
        sys.exit(1)

    ndnf_ok = None
    ndnp_ok = None

    if ndnf_configured:
        ndnf_ok = test_credentials("NDNF (Online Transaction / 幕前支付)", get_ndnf_credentials)
    else:
        print("\n--- NDNF (Online Transaction / 幕前支付) ---")
        print("  SKIPPED (not configured)")

    if ndnp_configured:
        ndnp_ok = test_credentials("NDNP (Recurring Payment / 定期定額)", get_ndnp_credentials)
    else:
        print("\n--- NDNP (Recurring Payment / 定期定額) ---")
        print("  SKIPPED (not configured)")

    # Summary
    print(f"\n{'=' * 50}")
    print(f"SUMMARY")
    print(f"{'=' * 50}")
    if ndnf_ok is not None:
        print(f"  NDNF: {'PASS' if ndnf_ok else 'FAIL'}")
    else:
        print(f"  NDNF: SKIPPED")
    if ndnp_ok is not None:
        print(f"  NDNP: {'PASS' if ndnp_ok else 'FAIL'}")
    else:
        print(f"  NDNP: SKIPPED")

    any_failed = (ndnf_ok is False) or (ndnp_ok is False)
    if any_failed:
        print("\nSome checks failed.")
        sys.exit(1)

    print("\nAll configured checks passed.")


if __name__ == "__main__":
    main()
