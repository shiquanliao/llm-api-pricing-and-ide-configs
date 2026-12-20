# DeepSeek v4.1 1214 Flash：812速率与低价账单核验

> Canonical Source: [ChipperAI](https://chipperai.com/blog/cheapest-fastest-uncensored-deepseek-v4-1-1214-flash-812-token-s/?utm_source=github&utm_medium=articles&utm_campaign=cheapest-fastest-uncensored-deepseek-v4-1-1214-flash-812-token-s) | Updated: `2026-12-21`

## 24h 探针核验：812 token/s 还缺哪些证据

95.2% 的缓存输入占比，是所给价格页算出约 $0.0094／百万 token 的关键条件。标题中的 812 token/s 则没有附带测试记录，当前不能把它写成真机结论，更不能用它承诺单请求速度。

本文围绕“DeepSeek v4.1 1214 Flash 核心能力解析、实测与工程实践”展开证据核验。现有材料是第三方价格页，缺少官方发布原文、性能报告和 ChipperAI 的24小时探针数据。

正式实测应引用采集自 ChipperAI 生产探针节点（[chipperai.com](https://chipperai.com)）的记录。本次未获得这些记录，因此无法填写 TTFT、吞吐的 P50/P95、成功率及全天波动。

> [!VERDICT]
> 812 token/s 目前属于待核验速度声明；“最便宜”“最快”也缺少同口径横向样本支持。

TTFT 应从客户端发起请求计时，到首个非空正文片段结束；响应头和空增量都不算首字。推理模型还应单列首个推理片段时间，避免把内部推理等待混入正文解码速度。

吞吐必须注明是单请求生成速度，还是多并发聚合速度。缺少并发数、输出长度、地域和失败率，812 这个数字无法转换成容量预算。

## 高频工程场景：先定义通过，再比较速度

价格页将目标版本描述为 abliteration 修改版本，并标注文本输入、1M 上下文。这些属于页面声明，不能据此推导官方模型能力、完整长上下文准确率或多模态支持。

---

代码生成应使用固定仓库快照，要求模型输出可应用的补丁，再运行已有测试。记录首轮通过率、修复轮次与最终账单，才能识别“生成快、返工多”的实际代价。

长上下文要同时测冷请求与重复前缀请求，并把证据放在开头、中部和末尾。窗口长度只是容量声明；跨文件定位、引用准确率及缓存命中情况，需要分别验收。

结构化输出应交给 JSON 解析器与业务 Schema 双重校验，再统计重试成本。多模态能力没有对应证据，不能因为接口兼容就默认支持图片、音频或视频输入。

- [ ] 代码任务通过现有测试，并记录人工修复耗时。
- [ ] 长上下文任务核对引用位置，同时记录缓存 token。
- [ ] 结构化任务统计一次通过率与重试后的总费用。

ChipperAI 自动跟踪上游同步，但目标型号尚未进入当前451模型的可调用目录。现阶段可以用 `deepseek-chat`、`deepseek-r1`、`deepseek-v4-pro` 建立基线，结果只归属于实际调用的型号。

## 隐藏账单放大器：CompletionRatio 与实付核验

[来源价格页](https://compute.cheap/models/deepseek-v4-1-flash)标注核验日期为2026年12月14日，列出输入 $0.0938、缓存输入 $0.003、输出 $0.375／百万 token。它们是该页面的报价，不能直接当作 ChipperAI 的价格。

按页面显示的流量占比计算，`0.041×0.0938 + 0.952×0.003 + 0.0072×0.375 ≈ 0.009402`。这些占比合计100.02%，存在展示舍入；约 $0.0094 的分母包含输入与输出全部 token。

一旦缓存命中率下降，或者输出占比升高，混合低价就会变化。首次长文分析、频繁变更系统提示、长篇代码输出，都应按自己的流量结构重新计算。

---

以下为当前可调用模型的核验价格，每格依次为输入／输出，每百万 token。汇率统一为 `1 USD = ¥6.70`，公开组为 default（2.5折）与 vip（2.0折）。

<!-- LIVE_PRICING_MATRIX -->

| 模型 ID | 计费方式 | default (0.25x) 实付 | vip (0.20x) 实付 | 路由集群 |
| :--- | :---: | :---: | :---: | :---: |
| `deepseek-v4-pro` | 按量 (补全 2.0x) | **$0.75/$1.50 (¥5.03/¥10.05)** | **$0.60/$1.20 (¥4.02/¥8.04)** | `deepseek` |
| `deepseek-r1` | 按量 (补全 4.0x) | **$0.41/$1.65 (¥2.76/¥11.05)** | **$0.33/$1.32 (¥2.21/¥8.84)** | `deepseek` |
| `deepseek-chat` | 按量 (补全 4.0x) | **$0.25/$1.00 (¥1.68/¥6.70)** | **$0.20/$0.80 (¥1.34/¥5.36)** | `deepseek` |

CompletionRatio 表示补全计费倍率，但表内已经给出了输出实付单价。估算公式直接使用 `输入量×输入单价＋输出量×输出单价`，不能再乘一次补全倍率。

假设每月10万次请求，每次输入2000、输出500 token，即输入2亿、输出5000万。按展示单价估算，`deepseek-chat` 的 default 月费为 $100，约 ¥670；vip 为 $80，约 ¥536。

> [!COST]
> 同样请求量，若平均输出增至2000 token，default 月费升至 $250，约 ¥1675。请求数没有增加，输出长度已经把账单推高到2.5倍。

## 可复现脚本：测首字，也核算输出费用

下面使用当前可调用的 `deepseek-chat`，并按 default 展示单价估算费用。先安装 `openai` 并设置 `CHIPPERAI_API_KEY`；脚本会发起6次真实计费请求，最大并发为2。

```python title="bench.py"
# pip install openai
import asyncio
import json
import os
import time

from openai import AsyncOpenAI

MODEL = "deepseek-chat"
INPUT_USD_PER_M = 0.25
OUTPUT_USD_PER_M = 1.00
REQUESTS = 6
CONCURRENCY = 2

async def bench_one(client, semaphore, index):
    async with semaphore:
        started = time.perf_counter()
        first_text = None
        usage = None
        stream = None
        try:
            stream = await client.chat.completions.create(
                model=MODEL,
                messages=[{
                    "role": "user",
                    "content": (
                        "编写一个Python LRU缓存，附两个使用示例。"
                        f"\n测试编号：{index}"
                    ),
                }],
                max_tokens=512,
                stream=True,
                stream_options={"include_usage": True},
            )
            async for chunk in stream:
                if chunk.usage is not None:
                    usage = chunk.usage
                for choice in chunk.choices:
                    if choice.delta.content and first_text is None:
                        first_text = time.perf_counter()

            elapsed = time.perf_counter() - started
            result = {
                "id": index,
                "model": MODEL,
                "ttft_s": (
                    round(first_text - started, 3)
                    if first_text is not None else None
                ),
                "elapsed_s": round(elapsed, 3),
            }
            if usage is None:
                result["warning"] = "缺少usage，费用未知"
            else:
                cost = (
                    usage.prompt_tokens * INPUT_USD_PER_M
                    + usage.completion_tokens * OUTPUT_USD_PER_M
                ) / 1_000_000
                result.update({
                    "input_tokens": usage.prompt_tokens,
                    "output_tokens": usage.completion_tokens,
                    "e2e_output_tokens_per_s": round(
                        usage.completion_tokens / elapsed, 2
                    ),
                    "estimated_usd": round(cost, 8),
                    "estimated_cny": round(cost * 6.70, 8),
                })
            return result
        except Exception as exc:
            return {
                "id": index,
                "error_type": type(exc).__name__,
                "warning": "失败请求仍可能计费，请核对账单",
            }
        finally:
            if stream is not None:
                await stream.close()

async def main():
    semaphore = asyncio.Semaphore(CONCURRENCY)
    async with AsyncOpenAI(
        api_key=os.environ["CHIPPERAI_API_KEY"],
        base_url="https://chipperai.com/v1",
        timeout=120.0,
        max_retries=0,
    ) as client:
        results = await asyncio.gather(*(
            bench_one(client, semaphore, i)
            for i in range(REQUESTS)
        ))
    for result in results:
        print(json.dumps(result, ensure_ascii=False))
    print("已知费用估算 USD:", round(sum(
        row.get("estimated_usd", 0) for row in results
    ), 8))

if __name__ == "__main__":
    asyncio.run(main())
```

这里的 TTFT 不包含等待本地并发名额的时间，吞吐字段使用输出 token 除以请求全程，包含首字等待。它与稳态解码 TPS 口径不同，不能直接拿来验证812 token/s。

费用按返回的 usage 和展示单价估算，未单独抵扣缓存优惠，最终以账户账单为准。若切换模型或用户组，必须同步更新单价，也可用 [Token 成本计算器](https://chipperai.com/tools/cost-calculator/)复核业务月预算。
