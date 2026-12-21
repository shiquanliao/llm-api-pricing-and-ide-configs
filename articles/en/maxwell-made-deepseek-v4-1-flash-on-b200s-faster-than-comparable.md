# Maxwell’s B200 Win Over GB300: What the DeepSeek Benchmark Actually Proves

> Canonical Source: [ChipperAI](https://chipperai.com/en/blog/maxwell-made-deepseek-v4-1-flash-on-b200s-faster-than-comparable/?utm_source=github&utm_medium=articles&utm_campaign=maxwell-made-deepseek-v4-1-flash-on-b200s-faster-than-comparable) | Updated: `2026-12-22`

## 24h Live Telemetry Breakdown

**4× input pricing for output tokens** is the verified cost reality for `deepseek-v4.1-flash-1017`; a 24h TTFT or TPS finding is not available in the supplied evidence. No raw ChipperAI production telemetry probes, percentiles, or sample counts were provided. Attaching gateway latency numbers to Maxwell’s hardware result would manufacture a measurement.

The published result is still substantial. [DoubleAI’s “GB300 speed on B200 hardware”](https://www.doubleai.com/research/gb300-speed-on-b200-hardware) reports that Maxwell optimized DeepSeek-V4.1-Flash serving on NVIDIA B200s until it surpassed every **comparable published GB300 setup** in its comparison—not every possible GB300 deployment.

The source reports:

- “3× vLLM's peak throughput.”
- “A 2× speedup per user over vLLM on B200 at over a hundred concurrent sessions,” with answers arriving about 2× faster at 128 agents.
- A single agent running “about 30% faster than on the best published setup.”

Those are source-reported serving results, not independently reproduced measurements here. The supplied excerpt does not provide absolute TTFT milliseconds, absolute throughput values, complete deployment configurations, or the underlying samples. Consequently, there is no defensible numerical bridge from that chart to a request through [ChipperAI](https://chipperai.com).

The graph’s axes matter. Its horizontal measure includes the wait before generation starts; its vertical measure aggregates generated tokens per GPU per second across agents. Neither is interchangeable with a client’s decode-only TPS.

For a proper 24h gateway report, ChipperAI production telemetry probes would need matched request classes, timestamps, failures, token usage, and concurrency. Report TTFT and completion latency distributions alongside throughput—not a single average that conceals queueing.

## Real-World Workload Findings

**Maxwell made DeepSeek-v4.1-Flash on B200s faster than comparable GB300s** is a serving-stack claim with a bounded comparison set. The interesting engineering lesson is that hardware generation alone does not determine application latency. These results do not establish which optimization produced the gain; the supplied excerpt does not isolate the mechanisms.

- **Coding agents.** Multi-turn coding workflows are the strongest fit for the reported benchmark framing. A model generates a tool call, waits for execution, reads the result, and generates again; every sequential turn pays another scheduling and first-token delay. Faster complete responses can therefore matter more than a flattering decode-only rate.

  The failure mode is confusing faster responses with faster successful repairs. A coding evaluation should hold the repository task, tool harness, stopping criteria, and tests constant, then measure completion time and spend per passing task. The supplied source does not establish a coding-quality improvement.

- **Long context.** A short-prompt serving win does not establish performance on large repositories or document collections. Input processing, cache state, and queue contention can change the latency balance. Separate cold-context requests from repeated-prefix requests, and record actual input usage rather than assuming that a large context window is inexpensive to fill.

- **Structured output.** Tool-heavy applications need valid arguments and schema-conforming responses, not just quickly emitted text. Count parse failures, validation failures, and retries in the workload outcome. A fast malformed response can increase total latency and token spend once the application repairs it.

- **Multimodal requests.** The supplied material establishes no image, audio, or video capability for these model IDs. Catalog availability is not proof of modality support, and a text-serving benchmark cannot validate multimodal quality or latency. Check the specific request contract in the [API reference](https://chipperai.com/en/api-reference/) before constructing that workload.

All four featured IDs are verified live and callable on ChipperAI’s 451-model gateway. That establishes availability—not equivalence between the gateway deployment and DoubleAI’s benchmarked engine.

## Hidden Cost Multipliers & Verified Pricing

The verified rates below list **input/output prices per million tokens**. Billing uses **1 USD = ¥6.70 (USD:CNY = 1:6.7)**; the public tiers are **default (0.25x / 75% off)** and **vip (0.20x / 80% off)**.

<!-- LIVE_PRICING_MATRIX -->
| Model ID | Billing Mode | default (0.25x) | vip (0.20x) | Isolated Cluster |
| :--- | :---: | :---: | :---: | :---: |
| `deepseek-v4-pro` | Token (2.0x out) | **$0.75/$1.50 (¥5.03/¥10.05)** | **$0.60/$1.20 (¥4.02/¥8.04)** | `deepseek` |
| `deepseek-r1` | Token (4.0x out) | **$0.41/$1.65 (¥2.76/¥11.05)** | **$0.33/$1.32 (¥2.21/¥8.84)** | `deepseek` |
| `deepseek-chat` | Token (4.0x out) | **$0.25/$1.00 (¥1.68/¥6.70)** | **$0.20/$0.80 (¥1.34/¥5.36)** | `deepseek` |
| `deepseek-v4.1-flash-1017` | Token (4.0x out) | **$0.75/$3.00 (¥5.03/¥20.10)** | **$0.60/$2.40 (¥4.02/¥16.08)** | `deepseek` |

Consider an illustrative monthly Flash workload of **100 million input tokens and 25 million output tokens**. At default pricing, the bill is `(100 × $0.75) + (25 × $3.00) = $150.00`, or **¥1,005.00**. At vip pricing, it is `(100 × $0.60) + (25 × $2.40) = $120.00`, or **¥804.00**.

Output is only one-fifth of that workload’s total tokens, yet it accounts for half the token bill. Equal input and output volumes would make output responsible for 80% of Flash’s token cost. Faster generation does not change that arithmetic.

The hidden multipliers are application behaviors:

- Repeatedly resending growing histories.
- Retrying invalid tool calls.
- Generating unnecessary explanations.
- Continuing agent loops after sufficient evidence exists.

Budget from recorded usage, not visible response length alone, and do not assume unlisted cache discounts. Use the [cost calculator](https://chipperai.com/en/tools/cost-calculator/) to compare workload mixes.

A serving improvement may reduce waiting without reducing billed tokens. The useful business metric is **cost per successful task**, measured alongside completion latency and failure rate.

## Reproducible Latency Benchmark Script

This asynchronous benchmark uses the verified `deepseek-v4-pro` ID and canonical OpenAI-compatible endpoint. Install `openai`, set `CHIPPERAI_API_KEY`, and run the script with request count and concurrency as optional positional arguments. It disables SDK retries so failures remain visible rather than becoming hidden latency.

TTFT here means time until the first nonempty content, reasoning, or tool-call delta reaches the client. Per-request TPS means **reported completion tokens divided by full request duration**, not decode-only speed; usage-only events do not trigger TTFT. Missing usage remains missing rather than being estimated from stream chunks.

```python title="bench_deepseek.py"
# pip install openai
# export CHIPPERAI_API_KEY="..."
# python bench_deepseek.py 20 4
import asyncio
import json
import math
import os
import statistics
import sys
import time

from openai import AsyncOpenAI

MODEL = "deepseek-v4-pro"
PROMPT = (
    "Write a Python function that merges overlapping integer intervals. "
    "Include a brief explanation and three assert-based tests."
)


def summarize(values):
    if not values:
        return None
    ordered = sorted(values)
    return {
        "p50": statistics.median(ordered),
        "p95": ordered[math.ceil(0.95 * len(ordered)) - 1],
    }


async def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    concurrency = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    if count < 1 or concurrency < 1:
        raise ValueError("Request count and concurrency must be positive")

    semaphore = asyncio.Semaphore(concurrency)
    async with AsyncOpenAI(
        api_key=os.environ["CHIPPERAI_API_KEY"],
        base_url="https://chipperai.com/v1",
        timeout=180.0,
        max_retries=0,
    ) as client:

        async def request(index):
            async with semaphore:
                start = time.perf_counter()
                first = None
                tokens = None
                stream = None
                error = None
                try:
                    stream = await client.chat.completions.create(
                        model=MODEL,
                        messages=[{"role": "user", "content": PROMPT}],
                        max_tokens=512,
                        stream=True,
                        stream_options={"include_usage": True},
                    )
                    async for chunk in stream:
                        if chunk.usage is not None:
                            tokens = chunk.usage.completion_tokens
                        for choice in chunk.choices:
                            delta = choice.delta
                            generated = (
                                delta.content
                                or getattr(delta, "reasoning_content", None)
                                or getattr(delta, "reasoning", None)
                                or delta.tool_calls
                            )
                            if first is None and generated:
                                first = time.perf_counter()
                except Exception as exc:
                    error = f"{type(exc).__name__}: {exc}"
                finally:
                    end = time.perf_counter()
                    if stream is not None:
                        await stream.close()

                elapsed = end - start
                return {
                    "request": index,
                    "error": error,
                    "ttft_ms": (
                        (first - start) * 1000 if first is not None else None
                    ),
                    "e2e_ms": elapsed * 1000,
                    "completion_tokens": tokens,
                    "output_tps_e2e": (
                        tokens / elapsed if tokens is not None else None
                    ),
                }

        started = time.perf_counter()
        rows = await asyncio.gather(*(request(i) for i in range(count)))
        wall = time.perf_counter() - started

    good = [r for r in rows if r["error"] is None]
    for row in rows:
        print(json.dumps(row))

    complete_usage = bool(good) and all(
        r["completion_tokens"] is not None for r in good
    )
    print(json.dumps({
        "model": MODEL,
        "requests": count,
        "concurrency": concurrency,
        "successful_streams": len(good),
        "wall_seconds": wall,
        "ttft_ms": summarize([
            r["ttft_ms"] for r in good if r["ttft_ms"] is not None
        ]),
        "e2e_ms": summarize([r["e2e_ms"] for r in good]),
        "output_tps_e2e": summarize([
            r["output_tps_e2e"] for r in good
            if r["output_tps_e2e"] is not None
        ]),
        "successful_tokens_per_wall_second": (
            sum(r["completion_tokens"] for r in good) / wall
            if complete_usage else None
        ),
    }, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
```

The semaphore wait is excluded from per-request latency; aggregate wall time includes the entire batch. Gateway queueing after request dispatch remains inside TTFT. Treat “successful streams” as transport success, not proof that the generated code passes its tests.

Repeat across concurrency levels, prompt lengths, and output budgets before extending to a 24h collection window. Preserve raw rows, client location, timestamps, and error counts; repeated identical prompts can also introduce cache effects. This measures your gateway experience—it does not reproduce DoubleAI’s per-GPU AgentX comparison.
