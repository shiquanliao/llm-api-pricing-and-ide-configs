# 451 模型 AI API 透明价格表、反 Token 注水检测 CLI 与 Claude Code / Cursor 一键配置集

<p align="center">
  <a href="./README.md">English</a> | <strong>简体中文</strong> ·
  <a href="https://chipperai.com/zh/api-reference/?utm_source=github&utm_medium=readme-zh-nav&utm_campaign=top">34 接口在线调试台</a> ·
  <a href="https://chipperai.com/tools/cost-calculator/?utm_source=github&utm_medium=readme-zh-nav&utm_campaign=top">451 模型月费计算器</a> ·
  <a href="https://chipperai.com/tools/inflation-checker/?utm_source=github&utm_medium=readme-zh-nav&utm_campaign=top">中转站注水自测器</a>
</p>

本仓库由 **[ChipperAI (https://chipperai.com)](https://chipperai.com/?utm_source=github&utm_medium=readme-zh&utm_campaign=brand)** 每日自动同步更新，专为国内 AI 编程与 Agent 开发者提供**开源防坑工具、实时透明价格数据集与零出错 IDE 配置模板**：

- **全量 451 个已核验活跃模型实时价格**：覆盖按量 Token（292 个）与按次固定价视频/生图（159 个），支持美元/人民币双币种展示 → [`data/pricing-451-models.json`](./data/pricing-451-models.json) / [`data/pricing-table.md`](./data/pricing-table.md)
- **开源反 Token 注水审计脚本（MIT 协议，零依赖）**：[`tools/audit_relay_inflation.py`](./tools/audit_relay_inflation.py)，支持对**任意** OpenAI / Anthropic 中转站实测延迟、检测是否偷改 `CompletionRatio` 或暗箱注水
- **主流编程工具 10 秒防坑配置**：彻底避开 Claude Code 双 `/v1/v1` 404 报错，覆盖 **Claude Code CLI、Cursor、Cline、Roo Code、Cherry Studio、Dify、n8n、MCP** → [`configs/`](./configs/)
- **完整 34 端点 OpenAPI 3.1 规范**：覆盖 OpenAI、Anthropic 原生、Gemini 原生 `v1beta`、Midjourney、Veo 3.1、Sora 2、Kling、TTS/Whisper、Suno 与 Embeddings/Rerank → [`openapi/chipperai-openapi-3.1.json`](./openapi/chipperai-openapi-3.1.json)

---

## 一、10 秒自测你的中转站有没有“偷改倍率 / 注水 Token”

```bash
# 1. 离线账单复核（把任意中转站返回的 prompt/completion tokens 和实扣人民币填进去）
python3 tools/audit_relay_inflation.py \
  --offline-audit --model claude-sonnet-4-6 \
  --prompt-tokens 1000 --completion-tokens 1000 --charged-rmb 0.08

# 2. 线上直连测速 + 协议连通性审计（支持 OpenAI 与 Anthropic 原生 /v1/messages）
python3 tools/audit_relay_inflation.py \
  --protocol anthropic --base-url https://chipperai.com --api-key sk-your-key --model claude-sonnet-4-6
```

不想跑脚本？直接打开免注册网页版：**[AI 中转站注水自测器](https://chipperai.com/tools/inflation-checker/?utm_source=github&utm_medium=readme-zh&utm_campaign=inflation)** · **[451 模型成本计算器](https://chipperai.com/tools/cost-calculator/?utm_source=github&utm_medium=readme-zh&utm_campaign=calc)**。

---

## 二、热门旗舰实时透明价快照（更新于 `2026-12-21`）

坚持 **1 USD = ¥6.70 透明汇率** + 官方标准倍率严格对齐，公开分组直降：`default`（0.25x = 官方 2.5 折）、`vip`（0.20x = 官方 2.0 折）、企业大客户按量定制。按次模型强制采用固定 `ModelPrice` 封顶计费。

| 模型 ID | 独立故障隔离集群 | 计费模式 | 官方原价 (USD) | `default` (2.5折) | `vip` (2.0折) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `claude-opus-5-5` | `claude` | 按量 Token (1M) | $4.00 / $20.00 | **$0.96 / $4.79** (¥6.70/¥33.50) | **$0.77 / $3.83** (¥5.36/¥26.80) |
| `claude-sonnet-4-6` | `claude` | 按量 Token (1M) | $3.00 / $15.00 | **$0.72 / $3.59** (¥5.03/¥25.12) | **$0.57 / $2.87** (¥4.02/¥20.10) |
| `claude-haiku-4-5-20251001` | `claude` | 按量 Token (1M) | $1.00 / $5.00 | **$0.24 / $1.20** (¥1.68/¥8.38) | **$0.19 / $0.96** (¥1.34/¥6.70) |
| `gpt-5.4` | `openai` | 按量 Token (1M) | $1.25 / $10.00 | **$0.30 / $2.39** (¥2.09/¥16.75) | **$0.24 / $1.91** (¥1.68/¥13.40) |
| `gpt-4o` | `openai` | 按量 Token (1M) | $2.50 / $10.00 | **$0.60 / $2.39** (¥4.19/¥16.75) | **$0.48 / $1.91** (¥3.35/¥13.40) |
| `gemini-4-argon` | `gemini` | 按量 Token (1M) | $4.00 / $20.00 | **$0.96 / $4.79** (¥6.70/¥33.50) | **$0.77 / $3.83** (¥5.36/¥26.80) |
| `gemini-2.5-flash` | `gemini` | 按量 Token (1M) | $0.30 / $2.40 | **$0.07 / $0.57** (¥0.50/¥4.02) | **$0.06 / $0.46** (¥0.40/¥3.22) |
| `deepseek-v4-pro` | `deepseek` | 按量 Token (1M) | $3.00 / $6.00 | **$0.72 / $1.44** (¥5.03/¥10.05) | **$0.57 / $1.15** (¥4.02/¥8.04) |
| `deepseek-chat` | `deepseek` | 按量 Token (1M) | $1.00 / $4.00 | **$0.24 / $0.96** (¥1.68/¥6.70) | **$0.19 / $0.77** (¥1.34/¥5.36) |
| `grok-4.5` | `grok` | 按量 Token (1M) | $2.00 / $6.00 | **$0.48 / $1.44** (¥3.35/¥10.05) | **$0.38 / $1.15** (¥2.68/¥8.04) |
| `o3` | `fixed_per_call` | 按次固定价 | $0.600 / 次 | **$0.1436** (¥1.005) | **$0.1149** (¥0.804) |
| `veo3.1` | `fixed_per_call` | 按次固定价 | $1.000 / 次 | **$0.2393** (¥1.675) | **$0.1914** (¥1.340) |
| `sora-2` | `fixed_per_call` | 按次固定价 | $0.100 / 次 | **$0.0239** (¥0.168) | **$0.0191** (¥0.134) |
| `gpt-4o-image` | `fixed_per_call` | 按次固定价 | $0.040 / 次 | **$0.0096** (¥0.067) | **$0.0077** (¥0.054) |

> 查看全部 **451 个模型**：[`data/pricing-table.md`](./data/pricing-table.md) · [在线筛选模型广场](https://chipperai.com/zh/models/?utm_source=github&utm_medium=readme-zh&utm_campaign=models)

---

## 三、Claude Code / Cursor / Cline 零出错配置速查

### Claude Code CLI（原生 `/v1/messages` · 保留 Prompt Caching 省 90%）

```bash
# 切记：ANTHROPIC_BASE_URL 严禁加 /v1 后缀！
export ANTHROPIC_BASE_URL="https://chipperai.com"
export ANTHROPIC_AUTH_TOKEN="sk-your-chipperai-key"
claude --model claude-sonnet-4-6
```

更多客户端配置（Cursor / Cline / Roo Code / Cherry Studio / Dify / n8n / Python / Node.js）：
- [`configs/claude-code.sh`](./configs/claude-code.sh)
- [`configs/cursor-cline-cherry.md`](./configs/cursor-cline-cherry.md)
- [`configs/dify-n8n-mcp.md`](./configs/dify-n8n-mcp.md)
- [`configs/sdk-examples.py`](./configs/sdk-examples.py)
- [网页版 IDE 一键配置生成器（免注册）](https://chipperai.com/tools/config-generator/?utm_source=github&utm_medium=readme-zh&utm_campaign=cfg-gen)

---

## 四、在线接口文档与最新技术实测专栏

- **自建 34 接口在线调试台（免 Key 可直测 `/api/status`）**：[https://chipperai.com/zh/api-reference/](https://chipperai.com/zh/api-reference/?utm_source=github&utm_medium=readme-zh&utm_campaign=api-ref)
- **Apidog 国际版公开文档（含 `llms.txt` & MCP）**：[https://chipperai.apidog.io/](https://chipperai.apidog.io/)

### 最新原创技术文章（每日自动同步）
- [Claude Code、Cursor、Cline 与 Cherry Studio 接入全攻略（含 401/404/429/502/SSE 断流排障）](./articles/zh/claude-code-cursor-cline-setup-and-error-fix.md) · ([网页版](https://chipperai.com/blog/claude-code-cursor-cline-setup-and-error-fix/?utm_source=github&utm_medium=readme-zh&utm_campaign=claude-code-cursor-cline-setup-and-error-fix))
- [Cline v4.1.28 升级适配与零踩坑配置实战：已下线模型平滑替换与透明 1:6.7 成本优化](./articles/zh/cline-v4-1-28.md) · ([网页版](https://chipperai.com/blog/cline-v4-1-28/?utm_source=github&utm_medium=readme-zh&utm_campaign=cline-v4-1-28))
- [2026 旗舰编码与多模态视频模型 API 实付成本横评：Claude vs GPT-5.4 vs Gemini 4 vs DeepSeek vs Veo3.1](./articles/zh/flagship-coding-models-cost-benchmark-2026.md) · ([网页版](https://chipperai.com/blog/flagship-coding-models-cost-benchmark-2026/?utm_source=github&utm_medium=readme-zh&utm_campaign=flagship-coding-models-cost-benchmark-2026))
- [拆穿 AI API 中转站“低汇率注水”套路：1:6.7 透明计费与 451 模型逐项审计白皮书](./articles/zh/transparent-1-to-7-anti-inflation-audit.md) · ([网页版](https://chipperai.com/blog/transparent-1-to-7-anti-inflation-audit/?utm_source=github&utm_medium=readme-zh&utm_campaign=transparent-1-to-7-anti-inflation-audit))
- [Veo 3.1 vs Sora 2 视频生成 API 按次固定价终极横评：千次成本与异步轮询实战](./articles/zh/veo-3-1-vs-sora-2-fixed-per-call-video-generation-api-benchmark.md) · ([网页版](https://chipperai.com/blog/veo-3-1-vs-sora-2-fixed-per-call-video-generation-api-benchmark/?utm_source=github&utm_medium=readme-zh&utm_campaign=veo-3-1-vs-sora-2-fixed-per-call-video-generation-api-benchmark))
- [Anthropic Claude Opus 5.5 / Sonnet 5.5 工作流实战：Claude Code 配置、Prompt Caching 与降本 60%](./articles/zh/claude-opus-5-5-and-sonnet-4-6-api-guide.md) · ([网页版](https://chipperai.com/blog/claude-opus-5-5-and-sonnet-4-6-api-guide/?utm_source=github&utm_medium=readme-zh&utm_campaign=claude-opus-5-5-and-sonnet-4-6-api-guide))
- [Google Gemini 4（Neon / Carbon / Hydrogen）与 Gemini 3.1 Pro API 深度实测与原生 /v1beta 接入指南](./articles/zh/gemini-4-and-gemini-3-1-pro-api-guide.md) · ([网页版](https://chipperai.com/blog/gemini-4-and-gemini-3-1-pro-api-guide/?utm_source=github&utm_medium=readme-zh&utm_campaign=gemini-4-and-gemini-3-1-pro-api-guide))
- [2026 三大旗舰 API 终极横评：Gemini 4 vs GPT-6.1 Sol vs Claude Opus 5.5 编程、多模态与透明 1:6.7 成本对决](./articles/zh/gemini-4-vs-gpt-6-1-vs-claude-opus-5-5-benchmark.md) · ([网页版](https://chipperai.com/blog/gemini-4-vs-gpt-6-1-vs-claude-opus-5-5-benchmark/?utm_source=github&utm_medium=readme-zh&utm_campaign=gemini-4-vs-gpt-6-1-vs-claude-opus-5-5-benchmark))
- [Google Gemini 4 涨价 25%：月耗 5000 万 Token 团队的三条零停机降本出路](./articles/zh/google-raises-gemini-4-prices-by-25.md) · ([网页版](https://chipperai.com/blog/google-raises-gemini-4-prices-by-25/?utm_source=github&utm_medium=readme-zh&utm_campaign=google-raises-gemini-4-prices-by-25))
- [OpenAI GPT-6.1 Sol / GPT-6 Luna 与 GPT-5.4 深度拆解：新一代价格跳水、Responses API 实战与迁移指南](./articles/zh/gpt-6-1-sol-and-gpt-5-4-api-guide.md) · ([网页版](https://chipperai.com/blog/gpt-6-1-sol-and-gpt-5-4-api-guide/?utm_source=github&utm_medium=readme-zh&utm_campaign=gpt-6-1-sol-and-gpt-5-4-api-guide))
- [GPT-6.3 Astra 未上线前，工程团队应该用什么替代方案](./articles/zh/introducing-gpt-6-3-astra.md) · ([网页版](https://chipperai.com/blog/introducing-gpt-6-3-astra/?utm_source=github&utm_medium=readme-zh&utm_campaign=introducing-gpt-6-3-astra))
- [GPT-6.3 Astra核心能力解析：实测边界与工程实践](./articles/zh/gpt-6-3-astra.md) · ([网页版](https://chipperai.com/blog/gpt-6-3-astra/?utm_source=github&utm_medium=readme-zh&utm_campaign=gpt-6-3-astra))
- [Claude 烧 $200 画一张图？GPT-6.3 Astra 多模态管线实测与 ChipperAI 省钱路由](./articles/zh/gpt-6-3-astra-is-a-beast-at-video-creation-and-3d-modeling.md) · ([网页版](https://chipperai.com/blog/gpt-6-3-astra-is-a-beast-at-video-creation-and-3d-modeling/?utm_source=github&utm_medium=readme-zh&utm_campaign=gpt-6-3-astra-is-a-beast-at-video-creation-and-3d-modeling))
- [DeepSeek-v4.1-Flash-1214 发布初评：长程 Agent 能力翻倍，但 API 账单别算错](./articles/zh/deepseek-v4-1-flash-1214.md) · ([网页版](https://chipperai.com/blog/deepseek-v4-1-flash-1214/?utm_source=github&utm_medium=readme-zh&utm_campaign=deepseek-v4-1-flash-1214))
- [GPT-6.3 Astra 与 Claude Fable 5.2：一分差距背后的任务成本](./articles/zh/gpt-6-3-astra-is-1-point-behind-claude-fable-5-2-at-4x-lower.md) · ([网页版](https://chipperai.com/blog/gpt-6-3-astra-is-1-point-behind-claude-fable-5-2-at-4x-lower/?utm_source=github&utm_medium=readme-zh&utm_campaign=gpt-6-3-astra-is-1-point-behind-claude-fable-5-2-at-4x-lower))
