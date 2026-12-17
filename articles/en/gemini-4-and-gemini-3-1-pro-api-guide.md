# Google Gemini 4 (Neon, Carbon, Hydrogen) & Gemini 3.1 Pro API Lab: 1:6.7 Pricing & /v1beta Setup

> Canonical Source: [ChipperAI](https://chipperai.com/en/blog/gemini-4-and-gemini-3-1-pro-api-guide/?utm_source=github&utm_medium=articles&utm_campaign=gemini-4-and-gemini-3-1-pro-api-guide) | Updated: `2026-12-15`

## Gemini 4 Architecture & Ratio Economics: Why 5.0x Output Matters

Google's Gemini 4 lineup (`gemini-4-neon`, `gemini-4-carbon`, `gemini-4-hydrogen`) alongside `gemini-3.1-pro-preview` excels at full-repository analysis and native audio/image/video reasoning.

On ChipperAI (`chipperai.com`), all **451 active models** run across **7 fault-isolated channels** at transparent **1 USD = ¥6.70** settlement — cutting real production bills by **75% to 80%** (`default 0.25x` / `vip 0.20x`) with zero hidden completion markups.

## 1. Audited Gemini 4 & Gemini 3.1 / 2.5 Pricing Matrix (1:6.7)

| Model ID | ModelRatio / Completion | Official Nominal (USD/1M) | default (0.25x) RMB | vip (0.20x) RMB | Best Fit |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `gemini-4-carbon` | `2.0` / `5.0x` | `$4.00 / $20.00` | **¥6.70 / ¥33.50** | **¥5.36 / ¥26.80** | Frontier reasoning & multi-step planning |
| `gemini-4-neon` | `1.5` / `5.0x` | `$3.00 / $15.00` | **¥5.03 / ¥25.12** | **¥4.02 / ¥20.10** | All-round multimodal & coding workhorse |
| `gemini-3.1-pro-preview` | `1.0` / `6.0x` | `$2.00 / $12.00` | **¥3.35 / ¥20.10** | **¥2.68 / ¥16.08** | Long-context codebase & PDF analysis |
| `gemini-4-hydrogen` | `0.75` / `5.0x` | `$1.50 / $7.50` | **¥2.51 / ¥12.56** | **¥2.01 / ¥10.05** | Fast structured JSON extraction |
| `gemini-2.5-flash` | `0.15` / `8.0x` | `$0.30 / $2.40` | **¥0.50 / ¥4.02** | **¥0.40 / ¥3.22** | Sub-second classification & RAG routing |

> [!COST]
> Moving from `gemini-3.1-pro-preview` (`6.0x` completion ratio) to `gemini-4-hydrogen` (`5.0x`) brings 1M output tokens down to **¥12.56** on `default` (or **¥10.05** on `vip`).

## 2. Dual-Protocol Integration (OpenAI SDK & Native `/v1beta`)

```python title="gemini_openai_sdk.py"
from openai import OpenAI

client = OpenAI(
    base_url="https://chipperai.com/v1",
    api_key="sk-your-chipperai-key",
)

resp = client.chat.completions.create(
    model="gemini-4-neon",
    messages=[
        {"role": "system", "content": "You are a principal distributed systems architect."},
        {"role": "user", "content": "Review this 150k-token monorepo migration plan and output JSON milestones."},
    ],
    response_format={"type": "json_object"},
)
print(resp.choices[0].message.content, resp.usage)
```

```bash title="gemini_v1beta.sh"
curl -sS "https://chipperai.com/v1beta/models/gemini-4-neon:generateContent" \
  -H "Content-Type: application/json" \
  -H "x-goog-api-key: sk-your-chipperai-key" \
  -d '{"contents":[{"role":"user","parts":[{"text":"Compare SSE flush behavior across reverse proxies."}]}]}'
```

> [!TIP]
> Edge Caddy enforces `flush_interval -1` and `600s` read timeouts so `:streamGenerateContent` never buffers long reasoning outputs.

## 3. Production Tools & Live Comparisons

- Forecast spend in the [Token Cost Calculator](https://chipperai.com/en/tools/cost-calculator/) and audit live responses with the [Proxy Inflation Checker](https://chipperai.com/en/tools/inflation-checker/);
- Test `/v1beta` live in your browser on the [34-Endpoint API Reference](https://chipperai.com/en/api-reference/);
- Compare directly on [GPT-6.1 Sol vs Gemini 4 Neon](https://chipperai.com/en/compare/gpt-6-1-sol-vs-gemini-4-neon/).
