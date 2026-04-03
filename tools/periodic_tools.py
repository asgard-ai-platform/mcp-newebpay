"""Recurring payment tools — NDNP credit card periodic payment APIs."""

import time
from typing import Optional

from pydantic import Field

from app import mcp
from connectors.newebpay_client import newebpay_form_ndnp, newebpay_post_ndnp


@mcp.tool()
def create_period_payment(
    mer_order_no: str = Field(description="Unique merchant order number (max 30 chars)"),
    prod_desc: str = Field(description="Product/service name for this subscription (max 100 chars)"),
    period_amt: int = Field(description="Amount per period in TWD"),
    period_type: str = Field(description="Billing cycle type: D=fixed days, W=weekly, M=monthly, Y=yearly"),
    period_point: str = Field(description="Billing point: day-of-month for M (01-31), day interval for D (2-999), weekday for W (1-7), MMDD for Y"),
    period_start_type: int = Field(description="First period verification: 1=charge 10 TWD immediately, 2=charge full amount immediately, 3=charge on specified first date"),
    period_times: int = Field(description="Total number of billing periods"),
    payer_email: str = Field(description="Payer email for payment notifications"),
    return_url: Optional[str] = Field(default=None, description="URL to redirect after first payment"),
    notify_url: Optional[str] = Field(default=None, description="Backend notification URL for each period's authorization result"),
    back_url: Optional[str] = Field(default=None, description="URL for cancel/back button"),
    period_firstdate: Optional[str] = Field(default=None, description="First authorization date (YYYY/mm/dd), only for PeriodType=D and PeriodStartType=3"),
    period_memo: Optional[str] = Field(default=None, description="Memo for this mandate (max 255 chars)"),
) -> dict:
    """Create a recurring payment mandate and return encrypted form data for browser redirect.

    Returns the form action URL and encrypted fields. The caller should POST these
    fields to the URL to display NewebPay's periodic payment page.
    Test credit card: 4000-2211-1111-1111, expiry: any future date, CVV: 222.
    """
    params = {
        "RespondType": "JSON",
        "TimeStamp": str(int(time.time())),
        "Version": "1.5",
        "MerOrderNo": mer_order_no,
        "ProdDesc": prod_desc,
        "PeriodAmt": str(period_amt),
        "PeriodType": period_type,
        "PeriodPoint": period_point,
        "PeriodStartType": str(period_start_type),
        "PeriodTimes": str(period_times),
        "PayerEmail": payer_email,
    }
    if isinstance(return_url, str):
        params["ReturnURL"] = return_url
    if isinstance(notify_url, str):
        params["NotifyURL"] = notify_url
    if isinstance(back_url, str):
        params["BackURL"] = back_url
    if isinstance(period_firstdate, str):
        params["PeriodFirstdate"] = period_firstdate
    if isinstance(period_memo, str):
        params["PeriodMemo"] = period_memo

    return newebpay_form_ndnp("period_create", params)


@mcp.tool()
def alter_period_status(
    mer_order_no: str = Field(description="Merchant order number of the mandate"),
    period_no: str = Field(description="NewebPay mandate number (委託單號)"),
    alter_type: str = Field(description="New status: 'suspend' (暫停), 'terminate' (終止), or 'restart' (啟用)"),
) -> dict:
    """Modify a recurring payment mandate status — suspend, terminate, or restart."""
    return newebpay_post_ndnp("period_alter_status", {
        "RespondType": "JSON",
        "TimeStamp": str(int(time.time())),
        "Version": "1.0",
        "MerOrderNo": mer_order_no,
        "PeriodNo": period_no,
        "AlterType": alter_type,
    })


@mcp.tool()
def alter_period_content(
    mer_order_no: str = Field(description="Merchant order number of the mandate"),
    period_no: str = Field(description="NewebPay mandate number (委託單號)"),
    amt: int = Field(description="New authorization amount per period in TWD"),
    period_type: Optional[str] = Field(default=None, description="New period type: D=days, W=weekly, M=monthly, Y=yearly"),
    period_point: Optional[str] = Field(default=None, description="New billing point (day of month for M, day interval for D, etc.)"),
    period_times: Optional[int] = Field(default=None, description="New total number of authorization periods"),
    extday: Optional[str] = Field(default=None, description="New credit card expiry date (YYMM format)"),
    notify_url: Optional[str] = Field(default=None, description="New notification URL for authorization results"),
) -> dict:
    """Modify a recurring payment mandate content — amount, billing cycle, expiry, or notification URL."""
    params = {
        "RespondType": "JSON",
        "TimeStamp": str(int(time.time())),
        "Version": "1.0",
        "MerOrderNo": mer_order_no,
        "PeriodNo": period_no,
        "AlterAmt": str(amt),
    }
    if isinstance(period_type, str):
        params["PeriodType"] = period_type
    if isinstance(period_point, str):
        params["PeriodPoint"] = period_point
    if isinstance(period_times, int):
        params["PeriodTimes"] = str(period_times)
    if isinstance(extday, str):
        params["Extday"] = extday
    if isinstance(notify_url, str):
        params["NotifyURL"] = notify_url

    return newebpay_post_ndnp("period_alter_amt", params)
