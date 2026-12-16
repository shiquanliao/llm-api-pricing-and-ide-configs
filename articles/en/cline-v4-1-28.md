# Cline v4.1.28 (2026-12 Pricing & Engineering Guide)

> Canonical Source: [ChipperAI](https://chipperai.com/en/blog/cline-v4-1-28/?utm_source=github&utm_medium=articles&utm_campaign=cline-v4-1-28) | Updated: `2026-12-15`

## Executive Summary
ChipperAI (chipperai.com) now offers a transparent 1:6.7 billing rate (1 USD = ¥6.70) across 451 audited models served through 7 fault‑isolated channels. The v4.1.28 release refreshes the catalog, removes upstream‑deprecated OpenAI identifiers, and adds the Concentrate and Prima Labs providers.

## Model Catalog Updates (v4.1.28)
- OpenAI provider no longer lists deprecated IDs: `gpt-4o`, `gpt-4.1`, `gpt-5`, `gpt-5-mini`, `gpt-5.1`, `gpt-5.3-codex`, `o3`, `o3-pro`.  
- `gpt-5.3-codex-spark` removed from ChatGPT subscription tier.  
- New providers **Concentrate** and **Prima Labs** are now available for routing.  
- Third‑party license notices in the extension package have been updated accordingly.

## Verified Pricing
| Model ID | Billing Mode | default (0.25x) RMB | vip (0.20x) RMB | Isolated Channel |
| :--- | :---: | :---: | :---: | :---: |
| `gpt-5-mini` | Token (8.0x out) | **¥0.44 / ¥3.50 (1M)** | **¥0.35 / ¥2.80 (1M)** | `openai` |
| `gpt-4.1` | Token (4.0x out) | **¥3.50 / ¥13.40 (1M)** | **¥2.80 / ¥11.20 (1M)** | `openai` |
| `gpt-5.1` | Token (8.0x out) | **¥2.19 / ¥16.75 (1M)** | **¥1.75 / ¥13.40 (1M)** | `openai` |
| `gpt-4o` | Token (4.0x out) | **¥4.38 / ¥16.75 (1M)** | **¥3.50 / ¥13.40 (1M)** | `openai` |
| `o3-pro` | Fixed Per-Call | **¥2.100/call** | **¥1.680/call** | `fixed_per_call` |

## Integration Example
```bash
curl -X POST https://chipperai.com/v1/chat/completions \
  -H "Authorization: Bearer $CHIPPER_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
        "model": "gpt-4.1",
        "messages": [{"role": "user", "content": "Hello, ChipperAI!"}],
        "max_tokens": 128
      }'
```
Replace `$CHIPPER_API_KEY` with your secret key. The endpoint follows the OpenAI‑compatible schema and routes through the `openai` isolated channel.

## Tools & API Reference
- Estimate spend with the [Cost Calculator](https://chipperai.com/tools/cost-calculator/).  
- Track currency drift via the [Inflation Checker](https://chipperai.com/tools/inflation-checker/).  
- Generate client configs instantly using the [Config Generator](https://chipperai.com/tools/config-generator/).  
- Full endpoint specifications are documented in the [API Reference](/en/api
