# claude-opus-5-5 实测边界：延迟、输出倍率与月账单

> Canonical Source: [ChipperAI](https://chipperai.com/blog/deepseek-prices-may-be-causing-anthropic-to-influence-government/?utm_source=github&utm_medium=articles&utm_campaign=deepseek-prices-may-be-causing-anthropic-to-influence-government) | Updated: `2026-12-27`

## 24h 实时探针表现：先区分测量与推算

同样是每月一万次请求，输入各 4,000 token、输出各 1,000 token，`claude-opus-5-5` 的 default 预算是 **$90，而不是 $290**。这是价格推算，不是真机成绩；把已含补全倍率的输出单价再乘五，会凭空放大账单。

本次材料没有附上 ChipperAI 生产探针节点（chipperai.com）的 24h 原始记录，因此不能报告 TTFT、TPS 或可用率。对“claude-opus-5-5 核心能力解析、实测与工程实践”，先交代证据缺口，比补一组漂亮数字重要。

| 待核验指标 | 当前证据 | 正确记录口径 |
| :--- | :--- | :--- |
| TTFT p50/p95 | 未提供 | 发起请求至首个非空文本增量 |
| 单请求输出 TPS | 未提供 | 明确输出 token 与生成时间口径 |
| 24h 成功率 | 未提供 | 保留超时、限流和失败样本 |
| 并发退化 | 未提供 | 固定提示集，分别测试并发档位 |

> [!WARNING]
> 来源文章提出了“低价竞争可能推动监管游说”的解释，但没有提供建立因果关系的证据。价格比较不能替代游说记录、政策文件或相关方声明。

来源中的约 $0.033100 与 $0.000586 每请求，属于作者自己的估算口径。缺少相同任务、输入输出长度和验收标准，不能把二者直接变成本网关的成本倍数，更不能据此判断监管动机。

## 高频工程场景：把“模型强”改成可验收任务

代码生成先测仓库级补丁，而不是只看函数是否能运行。固定提交版本、测试集和工具权限，统计首次通过率、修复轮数及最终合并成本；没有这些记录，就不能宣布 Opus 比 Sonnet 更省钱。

低单价模型多跑一轮，也可能仍然便宜；高单价模型一次通过，也可能降低整体费用。应把测试执行、工具结果回填和失败重试全部算进任务账，而不是只截取最后一次成功响应。

### 长上下文与结构化输出的验收口径

长上下文推理应同时测信息检索与约束保持。把关键事实放在不同位置，加入相似干扰项，再检查答案引用是否能回到原文；支持长输入，不等于能稳定利用全部输入。

结构化输出要检查 JSON 解析、字段类型和业务约束，不能只看结果“像 JSON”。多模态还需单独验证接口支持、图片细节识别和计费方式，当前材料不足以给出任何模型的视觉成绩。

- [ ] 代码：使用隐藏测试，保留失败补丁与重试用量。
- [ ] 长上下文：记录命中率、错误引用率及输入增长曲线。
- [ ] 结构化输出：统计校验通过率，禁止静默修复后报成功。

> [!TIP]
> 分流依据应是“完成一个验收任务的费用”。先用统一任务集比较 `claude-opus-5-5` 与 `claude-sonnet-5-5`，再决定哪些请求需要升级模型。

## 隐藏账单放大器：CompletionRatio 与实付核验

下面由实时价格矩阵展示输入、输出每百万 token 的实付单价。公开组别为 default（0.25x / 2.5 折）和 vip（0.20x / 2.0 折），人民币统一按 **USD:CNY = 1:6.7（1 USD = ¥6.70）** 换算。

<!-- LIVE_PRICING_MATRIX -->

CompletionRatio 描述输出相对输入的计费倍率，并不意味着模型一定输出更多 token。表列输出单价已经体现该倍率，计费时只需用输入、输出用量分别相乘。

| 模型 | 组别 | 输入单价（元 / 百万 token） | 输出单价（元 / 百万 token） |
| :--- | :--- | ---: | ---: |
| `claude-opus-5-5` | default | ¥6.70 | ¥33.50 |
| `claude-opus-5-5` | vip | ¥5.36 | ¥26.80 |
| `claude-sonnet-5-5` | default | ¥3.35 | ¥16.75 |
| `claude-sonnet-5-5` | vip | ¥2.68 | ¥13.40 |

以无缓存、无额外工具费用的月度业务为例：10,000 次请求，共输入 4,000 万、输出 1,000 万 token。按上述单价推算，Opus 的 default / vip 月预算分别为 $90 / ¥603.00、$72 / ¥482.40；Sonnet 分别为 $45 / ¥301.50、$36 / ¥241.20。这些是预算，不是已经发生的扣款。

Opus 的 default 预算由输入 $40、输出 $50 构成，输出只占 token 总量的 20%，却占费用约 55.6%。若平均输出翻倍而输入不变，月预算会变成 $140，而非简单翻倍至 $180。

> [!COST]
> 真正容易漏算的是输出变长、失败重试和多轮工具回填。核验实付时，应按账户组别逐笔比对 usage 与账单，不再额外乘折扣或补全倍率。

## 可复现压测：打印 TTFT 与实付预估

以下脚本使用异步 HTTP 流式请求，默认并发二、共六次，并请求返回 usage。TTFT 从请求发出计至首个非空文本增量，包含客户端观测到的连接和网络耗时。

安装 `httpx`，设置 `CHIPPERAI_API_KEY` 后运行即可。示例仅允许已核验模型 `claude-opus-5-5`，价格使用对应公开组别；缺少 usage 时直接报告费用未知，不按字符数猜 token。

```python title="bench.py"
import asyncio
import json
import os
import time

import httpx

MODEL = os.getenv("MODEL", "claude-opus-5-5")
GROUP = os.getenv("GROUP", "default")
N = int(os.getenv("REQUESTS", "6"))
CONCURRENCY = int(os.getenv("CONCURRENCY", "2"))

# 美元 / 百万 token；输出单价已含补全倍率。
PRICES = {
    "claude-opus-5-5": {
        "default": (1.00, 5.00), "vip": (0.80, 4.00)
    },
}
PIN, POUT = PRICES[MODEL][GROUP]
KEY = os.environ["CHIPPERAI_API_KEY"]


async def probe(client, semaphore, index):
    async with semaphore:
        start = time.perf_counter()
        first = last = None
        usage = None
        payload = {
            "model": MODEL,
            "messages": [{
                "role": "user",
                "content": "编写一个 Python 去重函数，保持原顺序，并给出三个测试。"
            }],
            "max_tokens": 512,
            "stream": True,
            "stream_options": {"include_usage": True},
        }
        try:
            async with client.stream(
                "POST", "/chat/completions", json=payload
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line.startswith("data:"):
                        continue
                    data = line[5:].strip()
                    if data == "[DONE]":
                        break
                    event = json.loads(data)
                    if event.get("error"):
                        raise RuntimeError(str(event["error"]))
                    if event.get("usage"):
                        usage = event["usage"]
                    for choice in event.get("choices", []):
                        text = choice.get("delta", {}).get("content")
                        if isinstance(text, str) and text:
                            now = time.perf_counter()
                            if first is None:
                                first = now
                            last = now

            result = {
                "request": index,
                "ttft_s": round(first - start, 3) if first else None,
                "total_s": round(time.perf_counter() - start, 3),
                "usage": usage,
                "estimated_usd": None,
                "estimated_cny": None,
            }
            if usage:
                inp = usage.get("prompt_tokens")
                out = usage.get("completion_tokens")
                if isinstance(inp, int) and isinstance(out, int):
                    cost = (inp * PIN + out * POUT) / 1_000_000
                    result["estimated_usd"] = round(cost, 8)
                    result["estimated_cny"] = round(cost * 6.70, 8)
                    # 近似值：usage 输出量 / 文本首末增量间隔。
                    if first is not None and last > first:
                        result["approx_output_tps"] = round(
                            out / (last - first), 2
                        )
            print(json.dumps(result, ensure_ascii=False))
        except Exception as exc:
            print(json.dumps({
                "request": index,
                "error": str(exc),
                "elapsed_s": round(time.perf_counter() - start, 3),
                "billing_status": "unknown",
            }, ensure_ascii=False))


async def main():
    semaphore = asyncio.Semaphore(CONCURRENCY)
    async with httpx.AsyncClient(
        base_url="https://chipperai.com/v1/",
        headers={"Authorization": f"Bearer {KEY}"},
        timeout=httpx.Timeout(120.0, connect=15.0),
    ) as client:
        await asyncio.gather(*(
            probe(client, semaphore, i) for i in range(N)
        ))


if __name__ == "__main__":
    asyncio.run(main())
```

脚本的 TPS 只是近似诊断值：流式分块粒度、推理 token 都可能影响它，不能直接作为严格排名。若接口不支持返回流式 usage，应核对请求记录；不要把缺失用量记成零费用。

六次请求只是连通性检查，不是 24h 基准；正式实验需按小时覆盖负载波动，并保留完整失败记录。预算可用 [Token 成本计算器](https://chipperai.com/tools/cost-calculator/) 复核，最终采购仍应依据任务通过率、尾延迟和账单，而不是未经证实的监管叙事。
