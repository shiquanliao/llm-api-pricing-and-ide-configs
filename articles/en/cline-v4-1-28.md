# Cline v4.1.28 Migration & Workflow Playbook: Restoring Legacy OpenAI Models at 1:6.7

> Canonical Source: [ChipperAI](https://chipperai.com/en/blog/cline-v4-1-28/?utm_source=github&utm_medium=articles&utm_campaign=cline-v4-1-28) | Updated: `2026-12-15`

## Restoring Pruned OpenAI Models in Cline v4.1.28 in Under 3 Minutes

Cline v4.1.28 cleans up its built-in OpenAI provider dropdown — removing `gpt-4o`, `gpt-4.1`, `gpt-5-mini`, `gpt-5.1`, and `o3-pro` — while adding Concentrate and Prima Labs routing providers.

If your team's prompts and evaluation tests still depend on those exact model IDs, switch Cline's provider to **OpenAI Compatible** pointed at `https://chipperai.com/v1` to keep calling all 451 audited models on ChipperAI (`chipperai.com`) across 7 fault-isolated channels at transparent **1 USD = ¥6.70** billing.

> [!TIP]
> Split Cline's **Plan** mode (`gpt-5.1` or fixed-cap `o3-pro`) from **Act** mode (`gpt-5-mini`) to cut daily coding session bills by over 65%.

## 1. Audited Live Pricing for Cline OpenAI-Compatible Models (1:6.7)

| Model ID | Billing Mode | default (0.25x) RMB | vip (0.20x) RMB | Isolated Channel |
| :--- | :---: | :---: | :---: | :---: |
| `gpt-5-mini` | Token (8.0x out) | **¥0.42 / ¥3.35 (1M)** | **¥0.34 / ¥2.68 (1M)** | `openai` |
| `gpt-4.1` | Token (4.0x out) | **¥3.35 / ¥13.40 (1M)** | **¥2.68 / ¥10.72 (1M)** | `openai` |
| `gpt-5.1` | Token (8.0x out) | **¥2.09 / ¥16.75 (1M)** | **¥1.68 / ¥13.40 (1M)** | `openai` |
| `gpt-4o` | Token (4.0x out) | **¥4.19 / ¥16.75 (1M)** | **¥3.35 / ¥13.40 (1M)** | `openai` |
| `o3-pro` | Fixed Per-Call | **¥2.010 / call** | **¥1.608 / call** | `fixed_per_call` |

## 2. Copy-Paste Cline Settings & Connectivity Probe

Configure Cline's **OpenAI Compatible** panel directly (or export configs from the [IDE Config Generator](https://chipperai.com/en/tools/config-generator/)):

```json title="cline_openai_compatible.json"
{
  "apiProvider": "openai",
  "openAiBaseUrl": "https://chipperai.com/v1",
  "openAiApiKey": "sk-your-chipperai-key",
  "openAiModelId": "gpt-5-mini",
  "autoCondenseContext": true
}
```

Confirm gateway reachability from your shell before launching a long refactor:

```bash title="probe_cline.sh"
curl -sS -X POST "https://chipperai.com/v1/chat/completions" \
  -H "Authorization: Bearer $CHIPPERAI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"gpt-4.1","messages":[{"role":"user","content":"Reply with exactly: Cline Ready"}],"max_tokens":64}'
```

## 3. Session Cost-Control Checklist

- [ ] Enable `Auto Condense Context` in Cline settings to avoid replaying full file trees every turn
- [ ] Add `node_modules/`, `dist/`, and lockfiles to `.clineignore`
- [ ] Keep `gpt-5-mini` on Act mode and promote to `gpt-5.1` or `o3-pro` only for complex architecture steps
- [ ] Estimate spend with the [Token Cost Calculator](https://chipperai.com/en/tools/cost-calculator/), verify billing in the [Proxy Inflation Checker](https://chipperai.com/en/tools/inflation-checker/), and browse all 34 endpoints in the [API Reference](https://chipperai.com/en/api-reference/)
