"""Payment tools — NDNF online transaction APIs."""

import time
from typing import Optional

from pydantic import Field

from app import mcp
from connectors.newebpay_client import newebpay_form_ndnf, newebpay_post_ndnf, newebpay_query


@mcp.tool()
def create_mpg_payment(
    merchant_order_no: str = Field(description="Unique merchant order number (max 30 chars, alphanumeric and underscore only)"),
    amt: int = Field(description="Order amount in TWD (integer, no decimals)"),
    item_desc: str = Field(description="Item description (max 50 chars, UTF-8)"),
    email: Optional[str] = Field(default=None, description="Payer email for payment notification"),
    credit: Optional[int] = Field(default=None, description="Enable credit card: 1=enable, 0=disable"),
    webatm: Optional[int] = Field(default=None, description="Enable WebATM: 1=enable"),
    vacc: Optional[int] = Field(default=None, description="Enable ATM transfer: 1=enable"),
    cvs: Optional[int] = Field(default=None, description="Enable convenience store code payment: 1=enable"),
    barcode: Optional[int] = Field(default=None, description="Enable barcode payment: 1=enable"),
    linepay: Optional[int] = Field(default=None, description="Enable LINE Pay: 1=enable"),
    return_url: Optional[str] = Field(default=None, description="URL to redirect after payment completion"),
    notify_url: Optional[str] = Field(default=None, description="Backend notification URL for payment result"),
    client_back_url: Optional[str] = Field(default=None, description="URL for the 'back to store' button on NewebPay page"),
) -> dict:
    """Create an MPG payment and return the encrypted form data for browser redirect.

    Returns the form action URL and encrypted fields. The caller should POST these
    fields to the URL (e.g., open in a browser) to display NewebPay's payment page.
    Test credit card: 4000-2211-1111-1111, expiry: any future date, CVV: 222.
    """
    params = {
        "RespondType": "JSON",
        "TimeStamp": str(int(time.time())),
        "Version": "2.0",
        "MerchantOrderNo": merchant_order_no,
        "Amt": str(amt),
        "ItemDesc": item_desc,
    }
    if isinstance(email, str):
        params["Email"] = email
    if isinstance(credit, int):
        params["CREDIT"] = str(credit)
    if isinstance(webatm, int):
        params["WEBATM"] = str(webatm)
    if isinstance(vacc, int):
        params["VACC"] = str(vacc)
    if isinstance(cvs, int):
        params["CVS"] = str(cvs)
    if isinstance(barcode, int):
        params["BARCODE"] = str(barcode)
    if isinstance(linepay, int):
        params["LINEPAY"] = str(linepay)
    if isinstance(return_url, str):
        params["ReturnURL"] = return_url
    if isinstance(notify_url, str):
        params["NotifyURL"] = notify_url
    if isinstance(client_back_url, str):
        params["ClientBackURL"] = client_back_url

    return newebpay_form_ndnf("mpg_gateway", params)


@mcp.tool()
def query_trade(
    merchant_order_no: str = Field(description="Merchant order number to query"),
    amt: int = Field(description="Order amount in TWD (must match original transaction)"),
) -> dict:
    """Query a single transaction's status, including payment, close, and refund status."""
    return newebpay_query({
        "MerchantOrderNo": merchant_order_no,
        "Amt": str(amt),
    })


@mcp.tool()
def cancel_authorization(
    amt: int = Field(description="Authorization amount to cancel in TWD"),
    merchant_order_no: Optional[str] = Field(default=None, description="Merchant order number (use with index_type=1)"),
    trade_no: Optional[str] = Field(default=None, description="NewebPay trade number (use with index_type=2)"),
    index_type: int = Field(default=1, description="1=use merchant order number (default), 2=use NewebPay trade number"),
) -> dict:
    """Cancel a credit card authorization that has not been closed yet."""
    return newebpay_post_ndnf("cancel_auth", {
        "RespondType": "JSON",
        "Version": "1.0",
        "Amt": str(amt),
        "MerchantOrderNo": merchant_order_no or "",
        "TradeNo": trade_no or "",
        "TimeStamp": str(int(time.time())),
        "IndexType": str(index_type),
    })


@mcp.tool()
def close_refund(
    amt: int = Field(description="Amount to close or refund in TWD"),
    close_type: int = Field(description="1=request close (請款), 2=request refund (退款)"),
    merchant_order_no: Optional[str] = Field(default=None, description="Merchant order number (use with index_type=1)"),
    trade_no: Optional[str] = Field(default=None, description="NewebPay trade number (use with index_type=2)"),
    index_type: int = Field(default=1, description="1=use merchant order number (default), 2=use NewebPay trade number"),
    cancel: Optional[int] = Field(default=None, description="Set to 1 to cancel a pending close/refund request"),
) -> dict:
    """Request close, refund, cancel close, or cancel refund for a credit card transaction."""
    params = {
        "RespondType": "JSON",
        "Version": "1.1",
        "Amt": str(amt),
        "MerchantOrderNo": merchant_order_no or "",
        "TradeNo": trade_no or "",
        "TimeStamp": str(int(time.time())),
        "IndexType": str(index_type),
        "CloseType": str(close_type),
    }
    if isinstance(cancel, int):
        params["Cancel"] = str(cancel)

    return newebpay_post_ndnf("close_refund", params)


@mcp.tool()
def ewallet_refund(
    trade_no: str = Field(description="NewebPay trade number"),
    amt: int = Field(description="Refund amount in TWD"),
    payment_type: str = Field(description="Payment type: LINEPAY, ESUNWALLET, TAIWANPAY, TWQR, etc."),
) -> dict:
    """Refund an e-wallet payment (LINE Pay, Taiwan Pay, E.SUN Wallet, etc.)."""
    return newebpay_post_ndnf("ewallet_refund", {
        "RespondType": "JSON",
        "Version": "1.0",
        "TimeStamp": str(int(time.time())),
        "TradeNo": trade_no,
        "Amt": str(amt),
        "CloseType": "2",
        "PaymentType": payment_type,
    })
