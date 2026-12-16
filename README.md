# LLM API Pricing Benchmark (451 Models), Anti-Token-Inflation CLI & IDE Configs

<p align="center">
  <strong>English</strong> | <a href="./README.zh-CN.md">简体中文</a> ·
  <a href="https://chipperai.com/en/api-reference/?utm_source=github&utm_medium=readme-nav&utm_campaign=top">Interactive 34-Endpoint API Studio</a> ·
  <a href="https://chipperai.com/tools/cost-calculator/?utm_source=github&utm_medium=readme-nav&utm_campaign=top">Free 451-Model Cost Calculator</a> ·
  <a href="https://chipperai.com/tools/inflation-checker/?utm_source=github&utm_medium=readme-nav&utm_campaign=top">Token Inflation Checker</a>
</p>

<p align="center">
  <img alt="Verified Models" src="https://img.shields.io/badge/Verified%20Models-451-10b981?style=flat-square">
  <img alt="Live Endpoints" src="https://img.shields.io/badge/OpenAPI%203.1-34%20Endpoints-6366f1?style=flat-square">
  <img alt="Transparent Settlement" src="https://img.shields.io/badge/Settlement-1%20USD%20%3D%20%C2%A56.70-3b82f6?style=flat-square">
  <img alt="License" src="https://img.shields.io/badge/License-MIT-slate?style=flat-square">
</p>

A daily auto-synchronized open-source developer hub maintained by **[ChipperAI](https://chipperai.com/?utm_source=github&utm_medium=readme&utm_campaign=brand)**:

- **Live Verified Dataset**: **451 active models** (292 token-billed + 159 fixed per-call video/image/reasoning) — [`data/pricing-451-models.json`](./data/pricing-451-models.json) & [`data/pricing-table.md`](./data/pricing-table.md).
- **Standalone Anti-Token-Inflation Auditor CLI (MIT)**: Zero-dependency Python script [`tools/audit_relay_inflation.py`](./tools/audit_relay_inflation.py) to benchmark TTFT and mathematically detect hidden `CompletionRatio` markups on **any** OpenAI or Anthropic relay.
- **Zero-Pitfall IDE & SDK Configs**: Copy-ready setups for **Claude Code CLI** (prevents `/v1/v1/messages` 404), **Cursor**, **Cline**, **Roo Code**, **Cherry Studio**, **Dify**, **n8n**, **MCP**, Python & Node.js — [`configs/`](./configs/).
- **Full 34-Endpoint OpenAPI 3.1 Spec**: Import straight into Apidog / Apifox / Postman / Scalar — [`openapi/chipperai-openapi-3.1.json`](./openapi/chipperai-openapi-3.1.json).

---

## 1. Quickstart: Audit Any AI API Relay in 10 Seconds

Check if your current API relay is silently inflating `CompletionRatio` or exchange rates (runs 100% locally, zero dependencies):

```bash
# Offline bill check (compare reported prompt/completion tokens vs RMB billed)
python3 tools/audit_relay_inflation.py \
  --offline-audit --model claude-sonnet-4-6 \
  --prompt-tokens 1000 --completion-tokens 1000 --charged-rmb 0.08

# Live latency + billing probe (OpenAI-compatible or native Anthropic /v1/messages)
python3 tools/audit_relay_inflation.py \
  --protocol anthropic --base-url https://chipperai.com --api-key sk-your-key --model claude-sonnet-4-6
```

Prefer a browser UI with zero signup? Use our live **[Token Inflation Checker](https://chipperai.com/tools/inflation-checker/?utm_source=github&utm_medium=readme&utm_campaign=tool-inflation)** or **[451-Model Monthly Cost Calculator](https://chipperai.com/tools/cost-calculator/?utm_source=github&utm_medium=readme&utm_campaign=tool-calc)**.

---

## 2. Live Flagship Pricing Snapshot (Updated `2026-12-16`)

All prices use transparent `1 USD = ¥6.70` settlement aligned strictly with official ratios (`default = 0.25x` = 75% off official; `vip = 0.20x` = 80% off; Enterprise = Custom volume tier). Video/image/o3 models strictly enforce fixed `ModelPrice` caps.

| Model ID | Isolated Cluster | Billing Mode | Official List (USD) | `default` (25%) | `vip` (20%) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `claude-opus-5-5` | `claude` | Token / 1M | $4.00 / $20.00 | **$0.96 / $4.79** (¥6.70/¥33.50) | **$0.77 / $3.83** (¥5.36/¥26.80) |
| `claude-sonnet-4-6` | `claude` | Token / 1M | $3.00 / $15.00 | **$0.72 / $3.59** (¥5.03/¥25.12) | **$0.57 / $2.87** (¥4.02/¥20.10) |
| `claude-haiku-4-5-20251001` | `claude` | Token / 1M | $1.00 / $5.00 | **$0.24 / $1.20** (¥1.68/¥8.38) | **$0.19 / $0.96** (¥1.34/¥6.70) |
| `gpt-5.4` | `openai` | Token / 1M | $1.25 / $10.00 | **$0.30 / $2.39** (¥2.09/¥16.75) | **$0.24 / $1.91** (¥1.68/¥13.40) |
| `gpt-4o` | `openai` | Token / 1M | $2.50 / $10.00 | **$0.60 / $2.39** (¥4.19/¥16.75) | **$0.48 / $1.91** (¥3.35/¥13.40) |
| `gemini-4-argon` | `gemini` | Token / 1M | $4.00 / $20.00 | **$0.96 / $4.79** (¥6.70/¥33.50) | **$0.77 / $3.83** (¥5.36/¥26.80) |
| `gemini-2.5-flash` | `gemini` | Token / 1M | $0.30 / $2.40 | **$0.07 / $0.57** (¥0.50/¥4.02) | **$0.06 / $0.46** (¥0.40/¥3.22) |
| `deepseek-v4-pro` | `deepseek` | Token / 1M | $3.00 / $6.00 | **$0.72 / $1.44** (¥5.03/¥10.05) | **$0.57 / $1.15** (¥4.02/¥8.04) |
| `deepseek-chat` | `deepseek` | Token / 1M | $1.00 / $4.00 | **$0.24 / $0.96** (¥1.68/¥6.70) | **$0.19 / $0.77** (¥1.34/¥5.36) |
| `grok-4.5` | `grok` | Token / 1M | $2.00 / $6.00 | **$0.48 / $1.44** (¥3.35/¥10.05) | **$0.38 / $1.15** (¥2.68/¥8.04) |
| `o3` | `fixed_per_call` | Fixed / Call | $0.600 / call | **$0.1436** (¥1.005) | **$0.1149** (¥0.804) |
| `veo3.1` | `fixed_per_call` | Fixed / Call | $1.000 / call | **$0.2393** (¥1.675) | **$0.1914** (¥1.340) |
| `sora-2` | `fixed_per_call` | Fixed / Call | $0.100 / call | **$0.0239** (¥0.168) | **$0.0191** (¥0.134) |
| `gpt-4o-image` | `fixed_per_call` | Fixed / Call | $0.040 / call | **$0.0096** (¥0.067) | **$0.0077** (¥0.054) |

> View all **451 models**: [`data/pricing-table.md`](./data/pricing-table.md) · [`data/pricing-451-models.json`](./data/pricing-451-models.json) · [Live Interactive Models Plaza](https://chipperai.com/en/models/?utm_source=github&utm_medium=readme&utm_campaign=models-plaza)

---

## 3. Drop-In IDE & SDK Configurations

### Claude Code CLI (Native `/v1/messages` + Prompt Caching)

```bash
# CRITICAL: NEVER add /v1 to ANTHROPIC_BASE_URL
export ANTHROPIC_BASE_URL="https://chipperai.com"
export ANTHROPIC_AUTH_TOKEN="sk-your-chipperai-key"
claude --model claude-sonnet-4-6
```

### Cursor / Cline / Roo Code / OpenAI Python SDK

```python
from openai import OpenAI

client = OpenAI(base_url="https://chipperai.com/v1", api_key="sk-your-chipperai-key")
resp = client.chat.completions.create(
    model="gpt-5.4",
    messages=[{"role": "user", "content": "Hello from ChipperAI!"}],
)
print(resp.choices[0].message.content)
```

- Full configs: [`configs/claude-code.sh`](./configs/claude-code.sh) · [`configs/cursor-cline-cherry.md`](./configs/cursor-cline-cherry.md) · [`configs/dify-n8n-mcp.md`](./configs/dify-n8n-mcp.md) · [`configs/sdk-examples.py`](./configs/sdk-examples.py) · [`configs/node-examples.mjs`](./configs/node-examples.mjs)

---

## 4. Free Zero-Signup Developer Tools & Live Docs

| Resource | What It Does | Live URL |
| :--- | :--- | :--- |
| **Interactive API Studio (34 Endpoints)** | Test OpenAI, Claude, Gemini, Image, Video, Audio & `/api/status` live in browser | [https://chipperai.com/en/api-reference/](https://chipperai.com/en/api-reference/?utm_source=github&utm_medium=readme&utm_campaign=api-studio) |
| **451-Model Cost Calculator** | Compare official USD/CNY monthly bills vs `default` (0.25x) & `vip` (0.20x) | [https://chipperai.com/tools/cost-calculator/](https://chipperai.com/tools/cost-calculator/?utm_source=github&utm_medium=readme&utm_campaign=calc) |
| **Token Inflation Checker** | Detect hidden `CompletionRatio` or exchange-rate markups in 10 seconds | [https://chipperai.com/tools/inflation-checker/](https://chipperai.com/tools/inflation-checker/?utm_source=github&utm_medium=readme&utm_campaign=inflation) |
| **IDE Config Generator** | Auto-generate zero-pitfall configs for Claude Code, Cursor, Cline, Cherry Studio, Dify | [https://chipperai.com/tools/config-generator/](https://chipperai.com/tools/config-generator/?utm_source=github&utm_medium=readme&utm_campaign=cfg-gen) |
| **Apidog Public OpenAPI Docs** | Hosted OpenAPI 3.1 + `/llms.txt` + MCP reference | [https://chipperai.apidog.io/](https://chipperai.apidog.io/) |

---

## 5. Latest Engineering Benchmarks & Guides (Auto-Synced)

### English
- [Complete Setup & Troubleshooting Guide for Claude Code, Cursor, Cline & Cherry Studio (401/429/SSE Fixes)](./articles/en/claude-code-cursor-cline-setup-and-error-fix.md) · ([Live Web Guide](https://chipperai.com/en/blog/claude-code-cursor-cline-setup-and-error-fix/?utm_source=github&utm_medium=readme&utm_campaign=claude-code-cursor-cline-setup-and-error-fix))
- [Cline v4.1.28 (2026-12 Pricing & Engineering Guide)](./articles/en/cline-v4-1-28.md) · ([Live Web Guide](https://chipperai.com/en/blog/cline-v4-1-28/?utm_source=github&utm_medium=readme&utm_campaign=cline-v4-1-28))
- [2026 Frontier Coding & Video Model API Cost Benchmark — Claude vs GPT-5.4 vs Gemini 4 vs DeepSeek vs Veo3.1](./articles/en/flagship-coding-models-cost-benchmark-2026.md) · ([Live Web Guide](https://chipperai.com/en/blog/flagship-coding-models-cost-benchmark-2026/?utm_source=github&utm_medium=readme&utm_campaign=flagship-coding-models-cost-benchmark-2026))
- [Exposing Hidden Token Inflation in LLM API Proxies — Transparent 1:6.7 Billing Audit Across 451 Models](./articles/en/transparent-1-to-7-anti-inflation-audit.md) · ([Live Web Guide](https://chipperai.com/en/blog/transparent-1-to-7-anti-inflation-audit/?utm_source=github&utm_medium=readme&utm_campaign=transparent-1-to-7-anti-inflation-audit))
- [Anthropic Claude Opus 5.5, Opus 4.6 & Sonnet 4.6 Engineering Guide: Claude Code, Prompt Caching & Cost Control](./articles/en/claude-opus-5-5-and-sonnet-4-6-api-guide.md) · ([Live Web Guide](https://chipperai.com/en/blog/claude-opus-5-5-and-sonnet-4-6-api-guide/?utm_source=github&utm_medium=readme&utm_campaign=claude-opus-5-5-and-sonnet-4-6-api-guide))
- [Google Gemini 4 (Neon, Carbon, Hydrogen) & Gemini 3.1 Pro API Pricing, Benchmarks & Native /v1beta Guide](./articles/en/gemini-4-and-gemini-3-1-pro-api-guide.md) · ([Live Web Guide](https://chipperai.com/en/blog/gemini-4-and-gemini-3-1-pro-api-guide/?utm_source=github&utm_medium=readme&utm_campaign=gemini-4-and-gemini-3-1-pro-api-guide))
- [2026 Flagship Showdown: Gemini 4 vs GPT-6.1 Sol vs Claude Opus 5.5 — Coding, Multimodal & Transparent 1:6.7 Cost Benchmark](./articles/en/gemini-4-vs-gpt-6-1-vs-claude-opus-5-5-benchmark.md) · ([Live Web Guide](https://chipperai.com/en/blog/gemini-4-vs-gpt-6-1-vs-claude-opus-5-5-benchmark/?utm_source=github&utm_medium=readme&utm_campaign=gemini-4-vs-gpt-6-1-vs-claude-opus-5-5-benchmark))
- [Google Hikes Gemini 4 Prices 25%: Real-World Cost Impact & Mitigation Strategies](./articles/en/google-raises-gemini-4-prices-by-25.md) · ([Live Web Guide](https://chipperai.com/en/blog/google-raises-gemini-4-prices-by-25/?utm_source=github&utm_medium=readme&utm_campaign=google-raises-gemini-4-prices-by-25))
- [OpenAI GPT-6.1 Sol, GPT-6 Luna & GPT-5.4 API Guide: 66% Price Drop, Responses API & Migration Playbook](./articles/en/gpt-6-1-sol-and-gpt-5-4-api-guide.md) · ([Live Web Guide](https://chipperai.com/en/blog/gpt-6-1-sol-and-gpt-5-4-api-guide/?utm_source=github&utm_medium=readme&utm_campaign=gpt-6-1-sol-and-gpt-5-4-api-guide))
- [GPT-6.3 Astra Lands: Frontier Benchmarks, 3x Usage, and What It Means for API Teams](./articles/en/introducing-gpt-6-3-astra.md) · ([Live Web Guide](https://chipperai.com/en/blog/introducing-gpt-6-3-astra/?utm_source=github&utm_medium=readme&utm_campaign=introducing-gpt-6-3-astra))
- [Veo 3.1 vs Sora 2 Fixed Per-Call Video Generation API Benchmark (2026-12 Pricing & Engineering Guide)](./articles/en/veo-3-1-vs-sora-2-fixed-per-call-video-generation-api-benchmark.md) · ([Live Web Guide](https://chipperai.com/en/blog/veo-3-1-vs-sora-2-fixed-per-call-video-generation-api-benchmark/?utm_source=github&utm_medium=readme&utm_campaign=veo-3-1-vs-sora-2-fixed-per-call-video-generation-api-benchmark))
- [GPT-6.3 Astra: A 25% Speed Claim Still Needs a Production Latency Test](./articles/en/gpt-6-3-astra.md) · ([Live Web Guide](https://chipperai.com/en/blog/gpt-6-3-astra/?utm_source=github&utm_medium=readme&utm_campaign=gpt-6-3-astra))

### 中文专栏 ([完整中文说明](./README.zh-CN.md))
- [Claude Code、Cursor、Cline 与 Cherry Studio 接入透明中转全攻略（含 401/429/502/SSE 断流排障）](./articles/zh/claude-code-cursor-cline-setup-and-error-fix.md) · ([中文原文](https://chipperai.com/blog/claude-code-cursor-cline-setup-and-error-fix/?utm_source=github&utm_medium=readme&utm_campaign=claude-code-cursor-cline-setup-and-error-fix))
- [Cline v4.1.28 API 价格与接入指南（2026-12 实测与透明计费指南）](./articles/zh/cline-v4-1-28.md) · ([中文原文](https://chipperai.com/blog/cline-v4-1-28/?utm_source=github&utm_medium=readme&utm_campaign=cline-v4-1-28))
- [2026 旗舰编码与多模态视频模型 API 实付成本横评：Claude vs GPT-5.4 vs Gemini 4 vs DeepSeek vs Veo3.1](./articles/zh/flagship-coding-models-cost-benchmark-2026.md) · ([中文原文](https://chipperai.com/blog/flagship-coding-models-cost-benchmark-2026/?utm_source=github&utm_medium=readme&utm_campaign=flagship-coding-models-cost-benchmark-2026))
- [拆穿 AI API 中转站“低汇率注水”套路：1:6.7 透明计费与 451 模型逐项审计白皮书](./articles/zh/transparent-1-to-7-anti-inflation-audit.md) · ([中文原文](https://chipperai.com/blog/transparent-1-to-7-anti-inflation-audit/?utm_source=github&utm_medium=readme&utm_campaign=transparent-1-to-7-anti-inflation-audit))
- [Veo 3.1 vs Sora 2 视频生成 API 按次固定价终极横评（2026-12 实测与透明计费指南）](./articles/zh/veo-3-1-vs-sora-2-fixed-per-call-video-generation-api-benchmark.md) · ([中文原文](https://chipperai.com/blog/veo-3-1-vs-sora-2-fixed-per-call-video-generation-api-benchmark/?utm_source=github&utm_medium=readme&utm_campaign=veo-3-1-vs-sora-2-fixed-per-call-video-generation-api-benchmark))
- [Anthropic Claude Opus 5.5 / Opus 4.6 与 Sonnet 4.6 深度评测：Claude Code 架构重构、Prompt Caching 与成本控制](./articles/zh/claude-opus-5-5-and-sonnet-4-6-api-guide.md) · ([中文原文](https://chipperai.com/blog/claude-opus-5-5-and-sonnet-4-6-api-guide/?utm_source=github&utm_medium=readme&utm_campaign=claude-opus-5-5-and-sonnet-4-6-api-guide))
- [Google Gemini 4（Neon / Carbon / Hydrogen）与 Gemini 3.1 Pro API 深度实测、价格拆解与原生 /v1beta 接入指南](./articles/zh/gemini-4-and-gemini-3-1-pro-api-guide.md) · ([中文原文](https://chipperai.com/blog/gemini-4-and-gemini-3-1-pro-api-guide/?utm_source=github&utm_medium=readme&utm_campaign=gemini-4-and-gemini-3-1-pro-api-guide))
- [2026 三大旗舰 API 终极横评：Gemini 4 vs GPT-6.1 Sol vs Claude Opus 5.5 编程、多模态与透明 1:6.7 成本对决](./articles/zh/gemini-4-vs-gpt-6-1-vs-claude-opus-5-5-benchmark.md) · ([中文原文](https://chipperai.com/blog/gemini-4-vs-gpt-6-1-vs-claude-opus-5-5-benchmark/?utm_source=github&utm_medium=readme&utm_campaign=gemini-4-vs-gpt-6-1-vs-claude-opus-5-5-benchmark))
- [Google Gemini 4 涨价 25%：月耗 5000 万 Token 团队多掏 ¥2100 的三条出路](./articles/zh/google-raises-gemini-4-prices-by-25.md) · ([中文原文](https://chipperai.com/blog/google-raises-gemini-4-prices-by-25/?utm_source=github&utm_medium=readme&utm_campaign=google-raises-gemini-4-prices-by-25))
- [OpenAI GPT-6.1 Sol / GPT-6 Luna 与 GPT-5.4 深度拆解：新一代价格跳水、Responses API 实战与迁移指南](./articles/zh/gpt-6-1-sol-and-gpt-5-4-api-guide.md) · ([中文原文](https://chipperai.com/blog/gpt-6-1-sol-and-gpt-5-4-api-guide/?utm_source=github&utm_medium=readme&utm_campaign=gpt-6-1-sol-and-gpt-5-4-api-guide))
- [GPT-6.3 Astra 未上线前，工程团队应该用什么替代方案](./articles/zh/introducing-gpt-6-3-astra.md) · ([中文原文](https://chipperai.com/blog/introducing-gpt-6-3-astra/?utm_source=github&utm_medium=readme&utm_campaign=introducing-gpt-6-3-astra))
- [GPT-6.3 Astra核心能力解析：实测边界与工程实践](./articles/zh/gpt-6-3-astra.md) · ([中文原文](https://chipperai.com/blog/gpt-6-3-astra/?utm_source=github&utm_medium=readme&utm_campaign=gpt-6-3-astra))

---

*Licensed under MIT. Pricing dataset & OpenAPI spec automatically synchronized from [ChipperAI](https://chipperai.com/?utm_source=github&utm_medium=readme-footer&utm_campaign=hub).*
