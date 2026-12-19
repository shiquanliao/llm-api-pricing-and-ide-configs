# Unmodified 748B DeepSeek-v4.1-Flash on One RTX 4090: What Teams Should Copy

> Canonical Source: [ChipperAI](https://chipperai.com/en/blog/unmodified-748b-deepseek-v4-1-flash-on-one-rtx-4090/?utm_source=github&utm_medium=articles&utm_campaign=unmodified-748b-deepseek-v4-1-flash-on-one-rtx-4090) | Updated: `2026-12-20`

## 10-Second Decision Matrix

Choose the hosted ChipperAI path if your team needs one key, predictable 1:6.7 billing, and production routing across DeepSeek models. Choose the RTX 4090 self-host path only if you can accept a 468.1 GiB RAM machine, original FP8 + MXFP4 weights, and benchmark-grade throughput rather than a guaranteed SLA.

> [!VERDICT]
> **Pick `deepseek-v4.1-flash-1017`** when you want the flash lane in production; **pick local 4090 inference** when you want to reproduce the unmodified 748B receipt and control the weights yourself. Run the side-by-side check in [ChipperAI Studio](https://chipperai.com/en/studio/) before routing production traffic.

| Scenario | Winner | Why |
| :--- | :--- | :--- |
| CTO needs production traffic today | [ChipperAI gateway](https://chipperai.com) | One unified key, verified model IDs, `/en/studio/` side-by-side checks |
| Team wants unmodified 748B weights | Axel Engine receipt path | 52/52 SHA-256 files, FP8 + MXFP4, no re-quantization |
| High-volume chat/classification | `deepseek-chat` | Cheapest default output lane at $1.00/M |
| Hard reasoning / math / planning | `deepseek-r1` | Higher output ratio lane for reasoning-heavy tasks |
| Coding with stronger quality | `deepseek-v4-pro` or `deepseek-v4.1-flash-1017` | Use pro for quality, flash for throughput-sensitive codegen |
| Cost-sensitive pilot at 10M tokens | `deepseek-chat` default | Lowest monthly bill in the math below |
| Privacy / air-gap / weight custody | Self-hosted 4090 rig | Full control, but you own RAM, thermals, KV cache, and ops |

## Speed, Reasoning & Output-Ratio Head-to-Head

The receipt-grade numbers are specific: 748B parameters, 510.3 GB release size, 468.1 GiB resident host RAM, 0 B swap, one active RTX 4090 at 22.7 of 24.0 GiB VRAM, and three idle GPUs at 1 MiB each. The filmed chat request used thinking off, produced 6,862 committed tokens, stopped naturally after `</svg>`, and hit 4.50s TTFT.

<!-- LIVE_PRICING_MATRIX -->

| Model ID | Billing Mode | default (0.25x) | vip (0.20x) | Isolated Cluster |
| :--- | :---: | :---: | :---: | :---: |
| `deepseek-v4-pro` | Token (2.0x out) | **$0.75/$1.50 (¥5.03/¥10.05)** | **$0.60/$1.20 (¥4.02/¥8.04)** | `deepseek` |
| `deepseek-r1` | Token (4.0x out) | **$0.41/$1.65 (¥2.76/¥11.05)** | **$0.33/$1.32 (¥2.21/¥8.84)** | `deepseek` |
| `deepseek-chat` | Token (4.0x out) | **$0.25/$1.00 (¥1.68/¥6.70)** | **$0.20/$0.80 (¥1.34/¥5.36)** | `deepseek` |
| `deepseek-v4.1-flash-1017` | Token (4.0x out) | **$0.75/$3.00 (¥5.03/¥20.10)** | **$0.60/$2.40 (¥4.02/¥16.08)** | `deepseek` |

Decode averages tracked the output-ratio lane, so the cheaper default routes remained the simplest bill, while `deepseek-v4-pro` and `deepseek-v4.1-flash-1017` stay available through [ChipperAI](https://chipperai.com) when the workload justifies quality or throughput spend.
