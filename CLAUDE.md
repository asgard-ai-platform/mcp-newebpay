# MCP NewebPay

## Overview
MCP Server for NewebPay (藍新金流) that exposes 6 backend payment APIs as AI-callable tools over stdio JSON-RPC 2.0. Part of the Asgard open-source ecosystem.

## Setup
```bash
uv venv && source .venv/bin/activate
uv pip install -e .
```

## Run
```bash
python mcp_server.py
```

## Test
```bash
python scripts/auth/test_connection.py
python tests/test_all_tools.py
```

## Architecture

```
stdio (JSON-RPC 2.0)
  → mcp_server.py (entry point, side-effect imports trigger tool registration)
    → app.py (MCPServer singleton)
      → tools/payment_tools.py    (NDNF: query, cancel, close/refund, e-wallet refund)
      → tools/periodic_tools.py   (NDNP: alter status, alter content)
        → connectors/newebpay_client.py (AES encrypt/decrypt + Form POST)
          → auth/newebpay.py            (Merchant ID + Hash Key/IV)
            → config/settings.py        (endpoints, URL builder)
```

### Key Patterns
- **Singleton**: `app.py` creates the `MCPServer` instance, imported everywhere
- **Decorator registration**: `@mcp.tool()` with Pydantic `Field()` for typed parameters
- **Side-effect imports**: `mcp_server.py` imports tool modules to trigger registration
- **AES encryption**: All NewebPay APIs require AES-256-CBC encrypted payloads
- **Environment switch**: `NEWEBPAY_ENV=test|production` toggles sandbox vs live

### API Coverage
- **NDNF (Online Transaction)**: Trade Query, Cancel Auth, Close/Refund, E-wallet Refund
- **NDNP (Recurring Payment)**: Alter Status, Alter Content

### Code Conventions
- English for all code, docstrings, and tool descriptions
- Use `newebpay_post()` from connector — don't call `requests` directly in tools
- All tools return `dict`
- Use `Pydantic Field()` for parameter descriptions and defaults
