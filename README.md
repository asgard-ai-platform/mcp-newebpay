# MCP NewebPay

Model Context Protocol server for [NewebPay (藍新金流)](https://www.newebpay.com/) — Taiwan's leading payment gateway. Exposes 8 payment APIs as AI-callable tools.

[繁體中文](README.zh-TW.md)

Part of the [Asgard AI Platform](https://github.com/asgard-ai-platform) open-source ecosystem.

## Features

- **8 payment tools** covering payment creation, transaction queries, refunds, and recurring payment management
- **AES-256-CBC encryption** built-in — handles NewebPay's encryption/decryption protocol automatically
- **Test/Production switch** — single env var to toggle between sandbox and live environments
- **stdio JSON-RPC 2.0** — standard MCP transport

## Tools

### Payment (NDNF — Online Transaction)

| Tool | API | Description |
|------|-----|-------------|
| `create_mpg_payment` | NPA-F01 | Create a payment and return encrypted form data for browser redirect |
| `query_trade` | NPA-B02 | Query single transaction status, payment and refund details |
| `cancel_authorization` | NPA-B01 | Cancel credit card authorization |
| `close_refund` | NPA-B031~34 | Request close, refund, cancel close, or cancel refund |
| `ewallet_refund` | NPA-B06 | Refund e-wallet payments (LINE Pay, Taiwan Pay, etc.) |

### Recurring Payment (NDNP — Credit Card Periodic Payment)

| Tool | API | Description |
|------|-----|-------------|
| `create_period_payment` | NPA-B05 | Create a recurring mandate and return encrypted form data for browser redirect |
| `alter_period_status` | NPA-B051 | Suspend, terminate, or restart a recurring mandate |
| `alter_period_content` | NPA-B052 | Modify mandate amount, billing cycle, or expiry |

## Quick Start

### Install from PyPI

```bash
pip install mcp-newebpay
```

### Or clone and install locally

```bash
git clone https://github.com/asgard-ai-platform/mcp-newebpay.git
cd mcp-newebpay
uv venv && source .venv/bin/activate
uv pip install -e .
```

### Configure

```bash
cp .env.example .env
# Edit .env with your NewebPay credentials
```

Environment variables (configure only what you need):

| Variable | Description |
|----------|-------------|
| `NEWEBPAY_ENV` | `test` (default) or `production` |
| **NDNF — Online Transaction** | |
| `NEWEBPAY_NDNF_MERCHANT_ID` | Merchant ID for payment APIs |
| `NEWEBPAY_NDNF_HASH_KEY` | Hash Key (32 chars) |
| `NEWEBPAY_NDNF_HASH_IV` | Hash IV (16 chars) |
| **NDNP — Recurring Payment** | |
| `NEWEBPAY_NDNP_MERCHANT_ID` | Merchant ID for recurring APIs |
| `NEWEBPAY_NDNP_HASH_KEY` | Hash Key (32 chars) |
| `NEWEBPAY_NDNP_HASH_IV` | Hash IV (16 chars) |

> NDNF and NDNP may use different merchant accounts. Only configure the set you need — tools for unconfigured APIs will report a clear error if called.

### Run

```bash
python mcp_server.py
```

### Claude Code Integration

This project includes `.mcp.json` for auto-discovery. Add to your Claude Code config:

```json
{
  "mcpServers": {
    "newebpay": {
      "command": "python",
      "args": ["mcp_server.py"],
      "cwd": "/path/to/mcp-newebpay",
      "env": {
        "NEWEBPAY_ENV": "test",
        "NEWEBPAY_NDNF_MERCHANT_ID": "your_ndnf_merchant_id",
        "NEWEBPAY_NDNF_HASH_KEY": "your_ndnf_hash_key",
        "NEWEBPAY_NDNF_HASH_IV": "your_ndnf_hash_iv",
        "NEWEBPAY_NDNP_MERCHANT_ID": "your_ndnp_merchant_id",
        "NEWEBPAY_NDNP_HASH_KEY": "your_ndnp_hash_key",
        "NEWEBPAY_NDNP_HASH_IV": "your_ndnp_hash_iv"
      }
    }
  }
}
```

## Usage Examples

Once the MCP server is running and connected to your AI assistant, you can interact with NewebPay using natural language:

### Payment

> "Help me create a credit card payment for order A20250403001, amount NT$350, item: Annual membership"

> "Create a payment for NT$1,200, enable both credit card and ATM transfer, notify me at https://myshop.com/notify when done"

### Query

> "Check the status of order A20250403001, the amount was NT$350"

> "Has order A20250403001 been paid? What payment method was used?"

### Refund & Close

> "Request a close (settle) for trade number 26040313563142518, amount NT$350"

> "Refund NT$200 from order A20250403001"

> "Cancel the pending refund request for trade 26040313563142518"

### Cancel Authorization

> "Cancel the credit card authorization for order A20250403001, amount NT$350"

### Recurring Payment

> "Set up a monthly subscription of NT$99, billing on the 5th of each month, 12 periods total, payer email: user@example.com"

> "Pause the recurring mandate P260403144725zl3MVV for order SUB20250401"

> "Change the recurring amount to NT$149 for mandate P260403144725zl3MVV"

> "Resume the paused mandate P260403144725zl3MVV"

> "Terminate mandate P260403144725zl3MVV permanently"

### E-wallet Refund

> "Refund the LINE Pay transaction 26040300001234567, amount NT$500"

## Project Structure

```
mcp-newebpay/
├── app.py                       # MCPServer singleton
├── mcp_server.py                # Entry point (stdio transport)
├── config/settings.py           # Endpoints, URL builder, env switch
├── connectors/
│   └── newebpay_client.py       # AES encrypt/decrypt + Form POST
├── auth/
│   └── newebpay.py              # Merchant ID + Hash Key/IV credentials
├── tools/
│   ├── payment_tools.py         # NDNF: query, cancel, close/refund, e-wallet refund
│   └── periodic_tools.py        # NDNP: alter status, alter content
├── tests/test_all_tools.py      # E2E test runner
└── reference/                   # NewebPay official API docs (PDF)
```

## Testing

```bash
# Test connection with NewebPay API
python scripts/auth/test_connection.py

# Run all tool E2E tests
python tests/test_all_tools.py
```

## NewebPay API Reference

- [線上交易─幕前支付技術串接手冊 NDNF v1.2.1](reference/線上交易─幕前支付技術串接手冊_NDNF-1.2.1.pdf)
- [信用卡定期定額串接技術手冊 NDNP v1.0.7](reference/信用卡定期定額串接技術手冊_NDNP-1.0.7.pdf)

## License

MIT License — see [LICENSE](LICENSE) for details.

## Part of the Asgard Ecosystem

This server is part of the [Asgard AI Platform](https://github.com/asgard-ai-platform), connecting AI to real-world services across e-commerce, finance, government data, and more.
