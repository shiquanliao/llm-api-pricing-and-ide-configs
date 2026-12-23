# GPT-6.3 Astra Comes to Financial Services—What Engineers Can Verify Today

> Canonical Source: [ChipperAI](https://chipperai.com/en/blog/the-new-chatgpt-for-financial-services-gets-smarter-with-gpt-6-3/?utm_source=github&utm_medium=articles&utm_campaign=the-new-chatgpt-for-financial-services-gets-smarter-with-gpt-6-3) | Updated: `2026-12-24`

## 24h Live Telemetry Breakdown

**No 24h TTFT or TPS measurements were supplied for this release.** That prevents a defensible latency ranking—not an analysis of the announcement, availability, or token economics. The supplied ChipperAI snapshot covers 451 active models, but neither GPT-6.3 Astra nor GPT-6.3 is currently callable there.

OpenAI’s announcement, [“The new ChatGPT for Financial Services gets smarter with GPT-6.3 Astra”](https://openai.com/index/chatgpt-financial-services-updates), describes stronger financial reasoning, improved financial search, Company Screeners, and expanded financial data.

Those are release claims, not latency measurements. No numerical financial-quality benchmark appears in the supplied excerpt either.

> ChipperAI production telemetry probes ([chipperai.com](https://chipperai.com)) are the relevant source for gateway performance, but their actual probe readings were not included in this evidence package. There are consequently no verified TTFT or TPS numbers to quote verbatim. Publishing a percentile or throughput winner would manufacture evidence.

For a useful 24h comparison, retain request counts, failures, prompt sizes, output sizes, concurrency, and timestamps alongside latency. Measure TTFT from request dispatch to the first nonempty content chunk; role-only events do not count. Keep request-to-last-content throughput distinct from generation-only throughput, especially when comparing short answers with long financial narratives.

> [!WARNING]
> GPT-6.3 Astra and GPT-6.3 are not yet synchronized into ChipperAI’s active catalog. ChipperAI tracks upstream sync automatically; the runnable benchmark below uses the verified live model `search` instead.

## Real-World Workload Findings

The meaningful change in the announcement is workflow integration, not simply a newer model name. OpenAI says Astra was trained to use financial search tools more effectively, while the Financial Services product gains more precise search, company screening, LSEG consensus estimates, and Grata Intelligence private-company data.

The supplied material does not establish that these product capabilities are exposed through a generic model API.

- **Financial reasoning.** Acquisition-driven revenue growth illustrates the right evaluation target: can the system separate reported growth from underlying business performance? Test against analyst-reviewed cases with explicit reporting periods, acquisition dates, currency effects, and cited source passages. A fluent explanation still fails if its denominator or comparison period is wrong.
- **Coding.** For spreadsheet transformations, financial-data parsers, and reconciliation scripts, judge executable results rather than confidence. Require tests for missing values, negative balances, unit conversions, and fiscal-period alignment. The announcement does not provide coding results, so neither Astra nor the callable alternatives earn a coding-quality ranking here.
- **Long context.** Finding an answer inside a filing is different from reconciling several filings, footnotes, and restatements. Include questions where the latest disclosure supersedes an earlier figure, and score both the answer and its supporting evidence. More input capacity does not establish reliable cross-document reasoning.
- **Structured output and multimodal work.** Validate generated records against a schema, then check arithmetic and source references independently. For scanned statements or chart-heavy reports, evaluate extraction separately from interpretation, and verify image-input support for the exact endpoint before sending documents. Neither multimodal performance nor structured-output reliability is established by the supplied announcement.

Run `gpt-6-luna` and `gpt-6.1-sol` through the same controlled tasks before selecting either. The callable `search` model can also be evaluated separately, but its name alone does not establish access to OpenAI’s financial search, licensed datasets, or Company Screeners.

## Hidden Cost Multipliers & Verified Pricing

The verified snapshot below uses **1 USD = ¥6.70 (USD:CNY = 1:6.7)**. Public tiers are **default (0.25x / 75% off)** and **vip (0.20x / 80% off)**; token price pairs are input/output per million tokens. No Astra price was supplied, so none is inferred.

<!-- LIVE_PRICING_MATRIX -->

| Model ID | Billing Mode | default (0.25x) | vip (0.20x) | Isolated Cluster |
| :--- | :---: | :---: | :---: | :---: |
| `search` | Token (1.0x out) | **$0.05/$0.05 (¥0.34/¥0.34)** | **$0.04/$0.04 (¥0.27/¥0.27)** | `cn_and_open` |
| `gpt-6.1-sol` | Token (5.0x out) | **$0.50/$2.50 (¥3.35/¥16.75)** | **$0.40/$2.00 (¥2.68/¥13.40)** | `openai` |
| `gpt-6-luna` | Token (5.0x out) | **$0.03/$0.12 (¥0.17/¥0.84)** | **$0.02/$0.10 (¥0.13/¥0.67)** | `openai` |
| `gpt-5.4` | Token (8.0x out) | **$0.31/$2.50 (¥2.09/¥16.75)** | **$0.25/$2.00 (¥1.68/¥13.40)** | `openai` |

The table is reproduced verbatim, including an inconsistency worth flagging: `gpt-6-luna`’s displayed dollar pairs do not match its stated output multiplier, and some yuan entries do not reconcile with the displayed dollar amounts at the stipulated exchange rate. Treat these as verification issues, not extra precision. The example below uses the internally consistent `gpt-6.1-sol` row.

Consider an **illustrative**, not observed, monthly workload of 100,000 analyses, each consuming 8,000 input tokens and producing 2,000 output tokens. That totals 800 million input tokens and 200 million output tokens:

- **Default:** `(800 × $0.50) + (200 × $2.50) = $900`, or **¥6,030**.
- **VIP:** `(800 × $0.40) + (200 × $2.00) = $720`, or **¥4,824**.

Output represents only one-quarter as many tokens as input here, yet costs more. Doubling each answer’s length adds $500 at default pricing without changing document ingestion. A retry or validation pass adds its own measured token consumption; it is not automatically covered by the first request.

Retrieval calls, repeatedly inserted documents, failed schema checks, and agent loops all change the workload. Financial-data licensing and product subscriptions should be budgeted separately unless their inclusion is explicitly confirmed. Use the [ChipperAI cost calculator](https://chipperai.com/en/tools/cost-calculator/) with measured token totals, not a single average “cost per question.”

## Reproducible Latency Benchmark Script

This async harness measures real TTFT and request-to-last-content output TPS against the production gateway. Its TPS metric includes first-token waiting time; it is deliberately not labeled decode speed. Output counts come from streamed usage metadata, and missing usage remains missing rather than being estimated from characters.

Install dependencies with `pip install openai httpx`, set `CHIPPERAI_API_KEY`, and save the script as `bench.py`. It runs identical synthetic financial prompts against the verified live model `search` with fixed concurrency and prints one JSON record per request.

```python title="bench.py"
import asyncio
import json
import os
import time

import httpx
from openai import AsyncOpenAI

MODELS = ("search",)
REPEATS = 5
CONCURRENCY = 2
PROMPT = (
    "Synthetic financial exercise; use only these facts. "
    "Prior-year revenue was 100 million USD. Current-year revenue "
    "was 120 million USD, including 15 million from an acquisition. "
    "Assume no currency effects or divestitures. Calculate reported "
    "growth and growth excluding acquired revenue. State the "
    "denominator and limitations. Keep the answer under 150 words."
)


async def probe(client, semaphore, model, run):
    async with semaphore:
        row = {"model": model, "run": run}
        started = time.perf_counter()
        first = last = None
        output_tokens = None
        stream = None

        try:
            stream = await client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": PROMPT}],
                stream=True,
                stream_options={"include_usage": True},
                max_completion_tokens=512,
            )
            async for chunk in stream:
                now = time.perf_counter()
                if chunk.usage is not None:
                    output_tokens = chunk.usage.completion_tokens
                    row["input_tokens"] = chunk.usage.prompt_tokens

                for choice in chunk.choices:
                    if choice.delta.content:
                        if first is None:
                            first = now
                        last = now

            row["ttft_ms"] = (
                round((first - started) * 1000, 2)
                if first is not None else None
            )
            row["output_tokens"] = output_tokens
            row["request_to_last_content_tps"] = (
                round(output_tokens / (last - started), 2)
                if output_tokens is not None and last is not None
                else None
            )
            row["status"] = "ok" if first is not None else "no_content"
        except Exception as exc:
            row["status"] = "error"
            row["error_type"] = type(exc).__name__
        finally:
            if stream is not None:
                await stream.close()

        row["total_ms"] = round(
            (time.perf_counter() - started) * 1000, 2
        )
        print(json.dumps(row), flush=True)


async def main():
    semaphore = asyncio.Semaphore(CONCURRENCY)
    async with AsyncOpenAI(
        api_key=os.environ["CHIPPERAI_API_KEY"],
        base_url="https://chipperai.com/v1",
        max_retries=0,
        timeout=httpx.Timeout(120.0, connect=10.0),
    ) as client:
        await asyncio.gather(*(
            probe(client, semaphore, model, run)
            for run in range(REPEATS)
            for model in MODELS
        ))


if __name__ == "__main__":
    asyncio.run(main())
```

The timer starts after semaphore admission, excluding local queue wait while including SDK, connection, network, and server delays. Retries are disabled so failures stay visible. Usage-reported completion tokens may include non-visible tokens under a model’s accounting rules, so interpret TPS alongside output content and token semantics.

This is a smoke benchmark, not a substitute for 24h telemetry. Run it periodically across the full observation window, preserve errors, and add representative document-length and concurrency buckets. Only then publish latency percentiles—and keep those measurements separate from untested claims about Astra’s financial judgment.
