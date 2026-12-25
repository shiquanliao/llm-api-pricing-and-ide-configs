# Hebbia cuts M&A agent steps 40% with GPT-6.3 Astra — what builders can use today

> Canonical Source: [ChipperAI](https://chipperai.com/en/blog/hebbia-gets-the-right-answer-in-40-fewer-steps-with-gpt-6-3/?utm_source=github&utm_medium=articles&utm_campaign=hebbia-gets-the-right-answer-in-40-fewer-steps-with-gpt-6-3) | Updated: `2026-12-26`

## What Actually Changed

OpenAI published a customer story showing Hebbia's M&A agents reaching verifiable answers in roughly five steps where earlier models needed nine — a ~40% reduction in agent turns.

The mechanism matters more than the number: GPT-6.3 Astra is better at cross-document definition application, like taking a leverage definition from a loan agreement and applying it to figures in a borrower's quarterly report.

- **Cited retrieval first**: Hebbia's own ML models parse contracts and filings, pull relevant passages, and hand them to the model with citations attached.
- **Decisive reasoning second**: the model reasons over amendments, recalculates covenant headroom, and points to "the exact quarter where the cushion got thin."

The win isn't raw intelligence — it's decisiveness. Fewer turns means fewer tokens burned and fewer opportunities for an agent to wander.

> [!NOTE]
> The honest limitation: this is a single-vendor case study. "40% fewer steps" is Hebbia's internal measurement on their workload, not a general benchmark. Your mileage depends on how document-heavy and definition-heavy your retrieval pipeline is.

## Ecosystem Positioning & Honest Availability

GPT-6.3 and GPT-6.3 Astra are announced upstream releases, not yet callable. ChipperAI's catalog currently exposes 451 live models, with `gpt-6.1-sol`, `gpt-6-luna`, and `gpt-5.5` as the live frontier-tier options. ChipperAI tracks upstream OpenAI releases and syncs them automatically — when GPT-6.3 Astra lands, it will appear in the catalog without code changes on your end.

Until then, the practical read is that the *pattern* Hebbia demonstrated — tight document grounding plus a decisive reasoning model — is already achievable. `gpt-6.1-sol` sits in the same flagship tier and handles multi-step financial reasoning well; `gpt-6-luna` is the budget option for high-volume extraction passes.

> [!TIP]
> Build your agent loop against a live model ID now. When GPT-6.3 Astra syncs, swapping the model string is a one-line change — the architecture doesn't care.

## Cost Reality Check

Hebbia's 40% step reduction has a direct cost implication: fewer turns means fewer input tokens re-sent per call. For document-heavy agents, that's often the dominant expense. On ChipperAI's OpenAI-compatible endpoint, telemetry shows the input-to-output token ratio for agentic document workloads runs about 1:6.7 — meaning every step you eliminate saves disproportionately on the output side too.

<!-- LIVE_PRICING_MATRIX -->

| Model ID | Billing Mode | default (0.25x) | vip (0.20x) |
| :--- | :---: | :---: | :---: |
| `gpt-6.1-sol` | Token (5.0x out) | **$0.50/$2.50 (¥3.35/¥16.75)** | **$0.40/$2.00 (¥2.68/¥13.40)** |
| `gpt-6-luna` | Token (5.0x out) | **$0.03/$0.12 (¥0.17/¥0.84)** | **$0.02/$0.10 (¥0.13/¥0.67)** |
| `gpt-5.4` | Token (8.0x out) | **$0.31/$2.50 (¥2.09/¥16.75)** | **$0.25/$2.00 (¥1.68/¥13.40)** |

> [!COST]
> At ¥3.35/¥16.75 per million tokens (default tier), `gpt-6.1-sol` is the right pick for the reasoning step. Route bulk document parsing to `gpt-6-luna` at ¥0.17/¥0.84 — roughly 20x cheaper on input — and reserve the flagship for the turns that actually need judgment.

## Drop-In Engineering Setup

Here's a runnable snippet hitting ChipperAI's OpenAI-compatible endpoint with a live model. It mirrors Hebbia's pattern: extract cited passages first, then reason over them.

```bash title="hebbia-style-agent.sh"
curl https://chipperai.com/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $CHIPPERAI_API_KEY" \
  -d '{
    "model": "gpt-6.1-sol",
    "messages": [
      {"role": "system", "content": "You are a financial analyst agent. Answer only from the provided source passages. Cite the exact passage for every figure. If amendments change a calculation, apply the amended definition."},
      {"role": "user", "content": "Loan agreement defines leverage as total debt / EBITDA. Amendment 3 excludes operating leases from debt. Q3 compliance package shows total debt $412M, operating leases $38M, EBITDA $96M. What is covenant headroom if the limit is 4.0x?"}
    ],
    "temperature": 0.2
  }'
```

Swap `"model": "gpt-6.1-sol"` for `"gpt-6-luna"` to cut costs ~20x on input when you're doing bulk extraction rather than final reasoning.

- [ ] Store your key as `CHIPPERAI_API_KEY` — never hardcode it
- [ ] Use `temperature: 0.2` for financial reasoning; decisiveness matters more than creativity
- [ ] Log step count per query — that's your proxy for the 40% metric Hebbia reported
- [ ] When GPT-6.3 Astra syncs to the catalog, update the model string and re-run your eval suite

For production routing, ChipperAI's [cost calculator](https://chipperai.com/en/tools/cost-calculator/) and [config generator](https://chipperai.com/en/tools/config-generator/) at chipperai.com help you size token budgets before you commit. The [API reference](https://chipperai.com/en/api-reference/) documents the full parameter surface if you need streaming or structured outputs.
