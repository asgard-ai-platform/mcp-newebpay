# Changelog

## 0.1.1 (2026-12-15)

### Fixed
- Cap the `mcp` dependency below 2.0. mcp 2.x removed `mcp.server.fastmcp`, so fresh installs that resolved mcp 2.x failed at startup.

## 0.1.0 (2026-04-03)

### Added
- Initial release
- 6 AI-callable payment tools via MCP
- **Payment tools (NDNF)**: query_trade, cancel_authorization, close_refund, ewallet_refund
- **Recurring payment tools (NDNP)**: alter_period_status, alter_period_content
- AES-256-CBC encryption/decryption connector for NewebPay protocol
- Test/production environment switching via `NEWEBPAY_ENV`
- PyPI package: `mcp-newebpay`
- GitHub Actions publish workflow
