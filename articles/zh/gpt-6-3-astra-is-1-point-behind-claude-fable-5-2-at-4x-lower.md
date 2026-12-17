# GPT-6.3 Astra 与 Claude Fable 5.2：一分差距背后的任务成本

> Canonical Source: [ChipperAI](https://chipperai.com/blog/gpt-6-3-astra-is-1-point-behind-claude-fable-5-2-at-4x-lower/?utm_source=github&utm_medium=articles&utm_campaign=gpt-6-3-astra-is-1-point-behind-claude-fable-5-2-at-4x-lower) | Updated: `2026-12-18`

## 24h 实时探针表现：首字延迟与吞吐拆解

Artificial Analysis 的公开结果显示，GPT-6.3 Astra 最大努力档在 Intelligence Index 得分64，Claude Fable 5.2 得分65；对应单任务成本分别为 $6.13 和 $26.54。这个约4.3倍的成本差来自基准任务，不是 ChipperAI 的线上调用账单。

> [!VERDICT]
> 公开基准给出的是能力分与任务成本；ChipperAI 当前没有提供这两个新闻模型的24小时生产探针记录，不能据此报告 TTFT、P95 或 TPS。

数据来源需要分清：性能与任务成本取自 Artificial Analysis 发布内容，ChipperAI 生产探针节点（chipperai.com）才是网关运行数据的采集来源。此次没有收到探针记录，因此不把发布方基准伪装成线上实测，也不拿官方性能变化推算首字延迟。

Astra 的官方报道数据可用于判断任务结构：它以 64 分列 Intelligence Index 第二，落后 Fable 一分；在 FrontierCode-AA 2.0 上为48%，同样落后一分。长任务评测中的成本比较并不能替代你自己的延迟测量，网络、队列、输入长度和输出预算都会改变结果。

这两款模型目前都不在 ChipperAI 活跃的451模型目录中。ChipperAI 会跟踪上游目录同步；在实际出现可调用 ID 前，不能把新闻名称写进生产请求，下面的脚本改用目录中可调用的 gpt-6-luna。

## 高频工程场景实测

**代码生成：**公开材料显示，Astra 在 FrontierCode-AA 2.0 得分48%，比 Fable 低一分；Codex 配合 Astra 在 Coding Agent Index 得分55。对工程团队而言，基准差距值得关注，但还需用自己的仓库任务核对编译通过率、测试修复轮数与人工返工时间。

**长上下文推理：**Astra 的输入长度超过272K token 时，输入与输出采用分段定价，且新档位应用于整条请求；不能只把超出部分按高价计算。长上下文任务的账单因此可能跳档，提交前应核对完整输入长度与服务实际计费规则。

**结构化输出与多模态：**给定的比较材料没有提供 JSON Schema 遵循率或多模态任务数据，不能据此判断两者哪款更稳。上线前应针对目标字段做解析与约束校验，并单独记录拒答、格式修复和重试次数；这些重试也会增加实际 token 用量。

> [!WARNING]
> Artificial Analysis 指出，Astra 的 AA-Omniscience 幻觉率为64%，高于 Fable 的59%；高风险事实回答应增加检索、引用核验或人工复核，不能只按基准总分选型。

实测时建议固定提示词、输入样本、输出上限和并发数，再分别记录 TTFT、生成速度、成功率与最终用量。公开分数能帮忙挑候选模型，无法替代对你自己的任务集做回归。

## 隐藏账单放大器：CompletionRatio 与实付成本核验

CompletionRatio 的工程影响很直接：如果输出单价是输入的5倍，短输入、长输出的任务就不能按输入价格估算。以下价格为当前目录给定的实付单价，汇率统一按 1 USD = ¥6.70；模型的倍率与账户折扣会影响最终金额。

<!-- LIVE_PRICING_MATRIX -->

| 模型 ID | 计费方式 | default (0.25x) 实付 | vip (0.20x) 实付 | 路由集群 |
| :--- | :---: | :---: | :---: | :---: |
| `gpt-6.1-sol` | 按量 (补全 5.0x) | **$0.50/$2.50 (¥3.35/¥16.75)** | **$0.40/$2.00 (¥2.68/¥13.40)** | `openai` |
| `gpt-6-luna` | 按量 (补全 5.0x) | **$0.03/$0.12 (¥0.17/¥0.84)** | **$0.02/$0.10 (¥0.13/¥0.67)** | `openai` |
| `gpt-5.4` | 按量 (补全 8.0x) | **$0.31/$2.50 (¥2.09/¥16.75)** | **$0.25/$2.00 (¥1.68/¥13.40)** | `openai` |
| `claude-opus-5-5` | 按量 (补全 5.0x) | **$1.00/$5.00 (¥6.70/¥33.50)** | **$0.80/$4.00 (¥5.36/¥26.80)** | `claude` |

以 gpt-6.1-sol 的 default 档估算，每月1000万输入 token、200万输出 token，按表中每百万 token 单价计算，费用为 10,000,000 × $0.50 / 1,000,000 + 2,000,000 × $2.50 / 1,000,000 = $10，约 ¥67。若输出从200万增至600万，账单升至 $20；只看输入量会漏掉这部分增长。

Artificial Analysis 的 $6.13 与 $26.54 是其 Intelligence Index 任务的测算结果，不能直接当作上述 API 单价或任意业务的月账单。它适合说明该评测任务的成本差，生产预算则应使用自身 token 分布与当前目录实付价核算。

## 可复现延迟与成本压测脚本

下面的异步脚本通过 OpenAI SDK 连接 ChipperAI，调用当前可用的 gpt-6-luna。它测量首次收到文本的时间与生成吞吐，并从响应 usage 读取 token 数估算费用；估算采用表中 default 档单价，不是对新闻模型的测试结果。

```python title="async_bench.py"
import asyncio
import os
import time

from openai import AsyncOpenAI

MODEL = "gpt-6-luna"
INPUT_USD_PER_M = 0.03
OUTPUT_USD_PER_M = 0.12


async def main():
    client = AsyncOpenAI(
        api_key=os.environ["CHIPPERAI_API_KEY"],
        base_url="https://chipperai.com/v1",
    )
    started = time.perf_counter()
    first_text_at = None
    output_parts = []
    usage = None

    stream = await client.chat.completions.create(
        model=MODEL,
        messages=[{
            "role": "user",
            "content": "用 Python 写一个带重试的异步 HTTP 请求函数，并解释退避策略。",
        }],
        stream=True,
        stream_options={"include_usage": True},
    )

    async for chunk in stream:
        if chunk.usage is not None:
            usage = chunk.usage
        if not chunk.choices:
            continue
        text = chunk.choices[0].delta.content
        if text:
            if first_text_at is None:
                first_text_at = time.perf_counter()
            output_parts.append(text)

    ended = time.perf_counter()
    output = "".join(output_parts)
    elapsed = ended - started
    ttft = (first_text_at - started) if first_text_at else None

    if usage:
        input_tokens = usage.prompt_tokens
        output_tokens = usage.completion_tokens
        cost = (
            input_tokens * INPUT_USD_PER_M
            + output_tokens * OUTPUT_USD_PER_M
        ) / 1_000_000
        tps = output_tokens / max(ended - first_text_at, 1e-9)
        print(f"input_tokens={input_tokens} output_tokens={output_tokens}")
        print(f"estimated_cost_usd=${cost:.8f}")
        print(f"estimated_cost_cny=¥{cost * 6.70:.6f}")
        print(f"output_tps={tps:.2f}")
    else:
        print("服务端未返回 usage，无法按实际 token 数估算费用。")

    print(f"ttft_seconds={ttft:.3f}" if ttft else "ttft_seconds=unavailable")
    print(f"elapsed_seconds={elapsed:.3f}")
    print(f"output_chars={len(output)}")
    await client.close()


if __name__ == "__main__":
    asyncio.run(main())
```

运行前安装 `openai` Python 包，并设置 `CHIPPERAI_API_KEY`。要获得可比较的吞吐数据，应固定提示词与并发条件，重复运行并报告样本量和分位数；单次结果只描述这一请求，不能代表24小时稳定性。

- [ ] 确认请求使用的模型 ID 当前可调用。
- [ ] 保存提示词、输入长度、并发数与完整 usage。
- [ ] 将 TTFT、输出吞吐和费用按任务类型分别统计。

新闻模型同步到目录后，可再用同一任务集复测；在此之前，生产代码应使用当前可调用模型。需要按自己的 token 用量估账，可使用 [Token 成本计算器](https://chipperai.com/tools/cost-calculator/)。
