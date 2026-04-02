# Contributing to MCP NewebPay

Thank you for your interest in contributing!

## Development Setup

```bash
git clone https://github.com/asgard-ai-platform/mcp-newebpay.git
cd mcp-newebpay
uv venv && source .venv/bin/activate
uv pip install -e .
cp .env.example .env
# Fill in your NewebPay test credentials
```

## Testing

```bash
python scripts/auth/test_connection.py   # Verify credentials
python tests/test_all_tools.py           # Run E2E tests
```

## Adding a Tool

1. Choose the appropriate module: `tools/payment_tools.py` (NDNF) or `tools/periodic_tools.py` (NDNP)
2. Use `newebpay_post()` from `connectors/newebpay_client.py`
3. Decorate with `@mcp.tool()` and use Pydantic `Field()` for parameters
4. Add a test in `tests/test_all_tools.py`

## Pull Request Guidelines

- Keep PRs focused on a single change
- Write English code, docstrings, and tool descriptions
- Test against NewebPay sandbox before submitting
- Update CHANGELOG.md

## Reference Docs

Official NewebPay API docs are in `reference/` for quick lookup.
