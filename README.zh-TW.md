# MCP NewebPay

[藍新金流 (NewebPay)](https://www.newebpay.com/) 的 Model Context Protocol 伺服器 — 台灣領先的第三方支付平台。將 8 支支付 API 轉為 AI 可呼叫的工具。

[English](README.md)

[Asgard AI Platform](https://github.com/asgard-ai-platform) 開源生態系的一部分。

## 功能特色

- **8 個支付工具** — 涵蓋建立交易、交易查詢、退款、定期定額管理
- **內建 AES-256-CBC 加解密** — 自動處理藍新的加密協定
- **測試/正式環境切換** — 單一環境變數即可切換 sandbox 與正式環境
- **stdio JSON-RPC 2.0** — 標準 MCP 傳輸協定

## 工具列表

### 支付工具 (NDNF — 線上交易)

| 工具 | API | 說明 |
|------|-----|------|
| `create_mpg_payment` | NPA-F01 | 建立交易，回傳加密表單資料供瀏覽器跳轉 |
| `query_trade` | NPA-B02 | 查詢單筆交易狀態、付款及退款詳情 |
| `cancel_authorization` | NPA-B01 | 取消信用卡授權 |
| `close_refund` | NPA-B031~34 | 請款、退款、取消請款、取消退款 |
| `ewallet_refund` | NPA-B06 | 電子錢包退款 (LINE Pay、台灣 Pay 等) |

### 定期定額工具 (NDNP — 信用卡定期定額)

| 工具 | API | 說明 |
|------|-----|------|
| `create_period_payment` | NPA-B05 | 建立定期定額委託，回傳加密表單資料供瀏覽器跳轉 |
| `alter_period_status` | NPA-B051 | 暫停、終止或重新啟用委託 |
| `alter_period_content` | NPA-B052 | 修改委託金額、扣款週期或到期日 |

## 快速開始

### 從 PyPI 安裝

```bash
pip install mcp-newebpay
```

### 或 clone 並本地安裝

```bash
git clone https://github.com/asgard-ai-platform/mcp-newebpay.git
cd mcp-newebpay
uv venv && source .venv/bin/activate
uv pip install -e .
```

### 設定

```bash
cp .env.example .env
# 編輯 .env 填入藍新金流憑證
```

環境變數（只設定你需要的）：

| 變數 | 說明 |
|------|------|
| `NEWEBPAY_ENV` | `test` (預設) 或 `production` |
| **NDNF — 線上交易** | |
| `NEWEBPAY_NDNF_MERCHANT_ID` | 線上交易商店代號 |
| `NEWEBPAY_NDNF_HASH_KEY` | Hash Key (32 字元) |
| `NEWEBPAY_NDNF_HASH_IV` | Hash IV (16 字元) |
| **NDNP — 定期定額** | |
| `NEWEBPAY_NDNP_MERCHANT_ID` | 定期定額商店代號 |
| `NEWEBPAY_NDNP_HASH_KEY` | Hash Key (32 字元) |
| `NEWEBPAY_NDNP_HASH_IV` | Hash IV (16 字元) |

> NDNF 和 NDNP 可能使用不同商店帳號。只需設定你要用的那組 — 未設定的 API 工具在呼叫時會回傳明確錯誤。

### 啟動

```bash
python mcp_server.py
```

### Claude Code 整合

本專案包含 `.mcp.json` 自動發現設定。加入你的 Claude Code 設定：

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

## 使用範例

MCP Server 啟動並連接 AI 助手後，你可以用自然語言操作藍新金流：

### 建立交易

> 「幫我建立一筆信用卡交易，訂單編號 A20250403001，金額 350 元，品項：年費會員」

> 「建立一筆 1,200 元的交易，同時開啟信用卡和 ATM 轉帳，付款完成通知 https://myshop.com/notify」

### 查詢交易

> 「幫我查一下訂單 A20250403001 的狀態，金額是 350 元」

> 「訂單 A20250403001 付款了嗎？用什麼方式付的？」

### 請款與退款

> 「幫我對交易序號 26040313563142518 請款，金額 350 元」

> 「訂單 A20250403001 要退款 200 元」

> 「取消交易 26040313563142518 的退款申請」

### 取消授權

> 「取消訂單 A20250403001 的信用卡授權，金額 350 元」

### 定期定額

> 「建立一個月扣 99 元的訂閱，每月 5 號扣款，共 12 期，付款人信箱 user@example.com」

> 「暫停委託單 P260403144725zl3MVV，訂單編號 SUB20250401」

> 「把委託單 P260403144725zl3MVV 的金額改成 149 元」

> 「恢復委託單 P260403144725zl3MVV 的扣款」

> 「永久終止委託單 P260403144725zl3MVV」

### 電子錢包退款

> 「退款 LINE Pay 交易 26040300001234567，金額 500 元」

## 專案結構

```
mcp-newebpay/
├── app.py                       # MCPServer 單例
├── mcp_server.py                # 入口（stdio 傳輸）
├── config/settings.py           # API 端點、URL 建構、環境切換
├── connectors/
│   └── newebpay_client.py       # AES 加解密 + Form POST
├── auth/
│   └── newebpay.py              # 商店代號 + Hash Key/IV 憑證
├── tools/
│   ├── payment_tools.py         # NDNF：查詢、取消授權、請退款、電子錢包退款
│   └── periodic_tools.py        # NDNP：修改委託狀態、修改委託內容
├── tests/test_all_tools.py      # E2E 測試
└── reference/                   # 藍新金流官方 API 文件 (PDF)
```

## 測試

```bash
# 測試藍新金流 API 連線
python scripts/auth/test_connection.py

# 執行所有工具 E2E 測試
python tests/test_all_tools.py
```

## 藍新金流 API 參考文件

- [線上交易─幕前支付技術串接手冊 NDNF v1.2.1](reference/線上交易─幕前支付技術串接手冊_NDNF-1.2.1.pdf)
- [信用卡定期定額串接技術手冊 NDNP v1.0.7](reference/信用卡定期定額串接技術手冊_NDNP-1.0.7.pdf)

## 授權

MIT License — 詳見 [LICENSE](LICENSE)。

## Asgard 生態系

本伺服器為 [Asgard AI Platform](https://github.com/asgard-ai-platform) 的一部分，連接 AI 至電商、金融、政府開放資料等真實世界服務。
