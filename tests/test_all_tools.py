#!/usr/bin/env python3
"""E2E test runner for all MCP tools.

Runs each tool with test parameters against the live NewebPay sandbox API.
Requires valid credentials in environment variables.

Usage:
    python tests/test_all_tools.py
"""

import sys
import os
import asyncio
import traceback

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import tool modules to trigger @mcp.tool() registration
import tools.payment_tools  # noqa: F401
import tools.periodic_tools  # noqa: F401

from app import mcp


results = []


def run_test(name: str, fn, **kwargs):
    """Run a single tool test and record the result."""
    print(f"\n{'='*60}")
    print(f"TEST: {name}")
    print(f"{'='*60}")
    try:
        result = fn(**kwargs)
        print(f"  PASS")
        if isinstance(result, dict):
            for key, value in result.items():
                preview = str(value)
                if len(preview) > 100:
                    preview = preview[:100] + "..."
                print(f"    {key}: {preview}")
        results.append(("PASS", name))
    except Exception as e:
        print(f"  FAIL: {e}")
        traceback.print_exc()
        results.append(("FAIL", name))


def main():
    # Verify tool count
    tools_list = asyncio.run(mcp.list_tools())
    print(f"Registered tools: {len(tools_list)}")
    for tool in tools_list:
        print(f"  - {tool.name}: {tool.description[:80] if tool.description else 'no description'}")

    print(f"\n{'#'*60}")
    print(f"RUNNING E2E TESTS")
    print(f"{'#'*60}")

    # =========================================================================
    # Payment Tools (NDNF)
    # =========================================================================

    # Test 1: query_trade — requires a valid order number from test environment
    # run_test("query_trade", tools.payment_tools.query_trade,
    #          merchant_order_no="TEST_ORDER_001", amt=100)

    # Test 2: cancel_authorization — requires an authorized but unclosed transaction
    # run_test("cancel_authorization", tools.payment_tools.cancel_authorization,
    #          trade_no="TEST_TRADE_NO", amt=100)

    # Test 3: close_refund — requires a successful transaction
    # run_test("close_refund", tools.payment_tools.close_refund,
    #          trade_no="TEST_TRADE_NO", amt=100, close_type=1)

    # Test 4: ewallet_refund — requires a successful e-wallet transaction
    # run_test("ewallet_refund", tools.payment_tools.ewallet_refund,
    #          trade_no="TEST_TRADE_NO", amt=100, payment_type="LINEPAY")

    # =========================================================================
    # Recurring Payment Tools (NDNP)
    # =========================================================================

    # Test 5: alter_period_status — requires an active mandate
    # run_test("alter_period_status", tools.periodic_tools.alter_period_status,
    #          mer_order_no="TEST_ORDER", period_no="TEST_PERIOD_NO",
    #          alter_type="suspend")

    # Test 6: alter_period_content — requires an active mandate
    # run_test("alter_period_content", tools.periodic_tools.alter_period_content,
    #          mer_order_no="TEST_ORDER", period_no="TEST_PERIOD_NO", amt=200)

    # =========================================================================
    # Summary
    # =========================================================================
    print(f"\n{'#'*60}")
    print(f"TEST SUMMARY")
    print(f"{'#'*60}")

    passed = sum(1 for status, _ in results if status == "PASS")
    failed = sum(1 for status, _ in results if status == "FAIL")

    for status, name in results:
        icon = "+" if status == "PASS" else "X"
        print(f"  [{icon}] {name}")

    print(f"\nTotal: {len(results)} | Passed: {passed} | Failed: {failed}")

    if failed > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
