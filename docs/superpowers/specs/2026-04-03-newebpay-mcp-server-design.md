# NewebPay MCP Server Design Spec

## Overview

MCP Server for NewebPay (藍新金流) that exposes 6 backend payment APIs as AI-callable tools via stdio JSON-RPC 2.0. Part of the Asgard open-source ecosystem.

## Scope

Full coverage of NewebPay's **server-to-server** APIs from two official documents, excluding browser-redirect (幕前) flows:

### Included (6 APIs)

**From NDNF - 線上交易幕前支付 (v1.2.1):**
- Trade Query [NPA-B02] — single transaction query
- Cancel Authorization [NPA-B01] — cancel credit card auth
- Close/Refund [NPA-B031~34] — request close, refund, cancel close, cancel refund
- E-wallet Refund [NPA-B06] — e-wallet refund

**From NDNP - 信用卡定期定額 (v1.0.7):**
- Alter Status [NPA-B051] — suspend/terminate/restart mandate
- Alter Content [NPA-B052] — modify mandate amount/period/expiry

### Excluded

- MPG Transaction [NPA-F01] — requires browser redirect
- Create Subscription [NPA-B05] — requires browser redirect

## Architecture

```
stdio (JSON-RPC 2.0)
  → mcp_server.py (entry point)
    → app.py (MCPServer "mcp-newebpay")
      → tools/payment_tools.py    (NDNF: query, cancel, close/refund, e-wallet refund)
      → tools/periodic_tools.py   (NDNP: alter status, alter content)
        → connectors/newebpay_client.py  (AES encrypt/decrypt + Form POST + response parsing)
          → auth/newebpay.py             (Merchant ID + Hash Key + Hash IV from env)
            → config/settings.py         (endpoints, URL builder for prod/test)
```

## Auth Module — `auth/newebpay.py`

Environment variables:
- `NEWEBPAY_MERCHANT_ID` — merchant ID (e.g. MS127874575)
- `NEWEBPAY_HASH_KEY` — AES key (32 chars)
- `NEWEBPAY_HASH_IV` — AES IV (16 chars)

Provides `get_credentials() -> tuple[str, str, str]`.

No HTTP header auth — NewebPay uses AES encryption with these credentials.

## Connector — `connectors/newebpay_client.py`

### Core Functions

1. **AES-256-CBC Encrypt**: params dict → urlencode → AES encrypt (PKCS7) → hex string
2. **SHA256 Hash**: `HashKey={key}&{aes_data}&HashIV={iv}` → SHA256 → uppercase hex
3. **AES-256-CBC Decrypt**: hex string → hex2bin → AES decrypt → strip PKCS7 → parsed dict/JSON

### Unified POST Function

```python
def newebpay_post(endpoint_key: str, trade_params: dict, need_sha: bool = False) -> dict
```

Two POST payload formats:
- **NDNF** (payment APIs): `MerchantID`, `TradeInfo`, `TradeSha`, `Version`
- **NDNP** (periodic APIs): `MerchantID_`, `PostData_`

Dependency: `pycryptodome` for AES.

## Config — `config/settings.py`

- `NEWEBPAY_ENV` env var switches between test (`ccore.newebpay.com`) and production (`core.newebpay.com`)
- Default: `test`

Endpoints:
| Key | Path | API |
|-----|------|-----|
| `trade_query` | `/API/QueryTradeInfo` | NPA-B02 |
| `cancel_auth` | `/API/CreditCard/Cancel` | NPA-B01 |
| `close_refund` | `/API/CreditCard/Close` | NPA-B031~34 |
| `ewallet_refund` | `/API/CreditCard/Close` | NPA-B06 |
| `period_alter_status` | `/MPG/period/AlterStatus` | NPA-B051 |
| `period_alter_amt` | `/MPG/period/AlterAmt` | NPA-B052 |

## Tools

### `tools/payment_tools.py` (NDNF)

| Tool | API | Key Inputs | Description |
|------|-----|------------|-------------|
| `query_trade` | NPA-B02 | merchant_order_no, amt | Query single transaction status |
| `cancel_authorization` | NPA-B01 | trade_no, amt, index_type | Cancel credit card authorization |
| `close_refund` | NPA-B031~34 | trade_no, amt, close_type, cancel | Request/cancel close or refund |
| `ewallet_refund` | NPA-B06 | trade_no, amt, payment_type | Refund e-wallet payment |

### `tools/periodic_tools.py` (NDNP)

| Tool | API | Key Inputs | Description |
|------|-----|------------|-------------|
| `alter_period_status` | NPA-B051 | mer_order_no, period_no, alter_type | Suspend/terminate/restart mandate |
| `alter_period_content` | NPA-B052 | mer_order_no, period_no, amt, ... | Modify mandate amount/period/expiry |

All tools use Pydantic `Field()` for typed parameters with English descriptions, return `dict`.

## Template Cleanup

### Delete
- `connectors/rest_client.py`, `rss_client.py`, `scraper_client.py`, `mqtt_client.py`, `graphql_client.py`
- `auth/bearer.py`, `api_key.py`, `oauth2.py`, `none.py`
- `tools/sample_tools.py`

### Create
- `connectors/newebpay_client.py`
- `auth/newebpay.py`
- `.github/workflows/publish.yml`

### Rewrite
- `app.py`, `mcp_server.py`, `config/settings.py`
- `tests/test_all_tools.py`, `scripts/auth/test_connection.py`
- `pyproject.toml`, `.env.example`, `.mcp.json`
- `CLAUDE.md`, `README.md`, `README.zh-TW.md`, `CHANGELOG.md`, `CONTRIBUTING.md`

## PyPI Publishing

- Package name: `mcp-newebpay`
- Entry point: `mcp-newebpay = mcp_server:main`
- Dependencies: `requests`, `mcp`, `pycryptodome`
- GitHub Actions: release-triggered build + publish via OIDC

## Final Structure

```
mcp-newebpay/
├── .github/workflows/
│   └── publish.yml
├── app.py
├── mcp_server.py
├── config/settings.py
├── connectors/
│   ├── __init__.py
│   └── newebpay_client.py
├── auth/
│   ├── __init__.py
│   └── newebpay.py
├── tools/
│   ├── __init__.py
│   ├── payment_tools.py
│   └── periodic_tools.py
├── tests/test_all_tools.py
├── scripts/auth/test_connection.py
├── reference/
│   ├── 信用卡定期定額串接技術手冊_NDNP-1.0.7.pdf
│   └── 線上交易─幕前支付技術串接手冊_NDNF-1.2.1.pdf
├── pyproject.toml
├── .env.example
├── .mcp.json
├── CLAUDE.md
├── README.md
├── README.zh-TW.md
├── CHANGELOG.md
├── CONTRIBUTING.md
└── LICENSE
```
