# 一张 RTX 4090 跑 748B DeepSeek V4.1 Flash 全流程实测

> Canonical Source: [ChipperAI](https://chipperai.com/blog/unmodified-748b-deepseek-v4-1-flash-on-one-rtx-4090/?utm_source=github&utm_medium=articles&utm_campaign=unmodified-748b-deepseek-v4-1-flash-on-one-rtx-4090) | Updated: `2026-12-20`

748B 全量权重在消费级硬件上的解码速度只有 78.76 tok/s、TTFT 4.5 秒——听起来像玩具，但对本地推理已经是突破。这篇不聊热情，聊四件事：该信哪档、成本怎么摊、路由怎么写、什么时候值得换。

## 一句话选型矩阵：不同业务场景该押注谁

先说结论，再给矩阵。

| 场景 | 押注模型 | 理由 |
| :--- | :--- | :--- |
| Agent 编程、架构重构、多步推理 | `deepseek-v4-pro` | 补全 2.0x 计费，输出 $1.50/M 最低单价覆盖能力档 |
| 高并发客服、分类、抽取 | `deepseek-chat` | 输出 $1.00/M，全场最低，吞吐优先 |
| 长链路思考、数学、Code Review | `deepseek-r1` | 4.0x 补全，输出 $1.65/M，推理质量换单价 |
| 多模态、长视频、图像任务 | 等 `deepseek-v4.1-flash-1017` 同步入目录再切 | 当前目录内无此能力档，勿硬塞 |

> [!VERDICT]
> 重架构直接上 v4-pro，批处理走 chat，r1 留给必须显式思考链的场景。flash-1017 已在线可调，但仅限文本推理；能力对标时记住它的输出价是 chat 的三倍，别为「新」付费。

## 速度、能力与单位成本深度硬碰硬

Axel Labs 的公开回执值得逐项拆开看：748B 官方 FP8+MXFP4 权重、52 个文件 SHA-256 全过、未做二次量化，宿主机常驻 468.1 GiB 内存、0 swap，GPU 只占 22.7 GiB VRAM。这不是省显存的 trick，是把权重驻留换成了内存带宽的买卖。

记录的一次请求：6,862 个输出 token，91.61 秒，decode 阶段 78.76 tok/s，端到端 74.91 tok/s（含 4.5 秒 TTFT）。注意同机 18 条短请求混合实测只有 42.81 tok/s——78.76 是单请求理想值，生产并发会显著打折。

<!-- LIVE_PRICING_MATRIX -->

这就是本地方案的真正代价：吞吐随并发塌陷，而 API 的 4.0x 补全计费只按 token 结算，不按你烧掉的内存和电。账单口径差异见下节。

> [!WARNING]
> 本地 4090 方案吃 468 GiB 内存，约合两台高配工作站的硬件预算。单请求 78 tok/s 听着快，并发 10 条就要排队；API 侧无此瓶颈。选本地不是为省钱，是为数据不出域或实验可控性。

## 10M / 50M Token 真实月度账单对决

以输出占大头的 Agent 场景估算：输入:输出 = 7:3 为典型比例（思考链任务更偏输出，按 1:1 算上限）。default（0.25x）组价目：`deepseek-chat` 输入 $0.25/M、输出 $1.00/M；

`deepseek-v4-pro` 输入 $0.75/M、输出 $1.50/M；`deepseek-v4.1-flash-1017` 输入 $0.75/M、输出 $3.00/M。

算式直接给（默认档，7:3 配比）：

- **10M token/月（7M in + 3M out）**：chat = 7×0.25 + 3×1.00 = **$4.75（¥31.83）**；v4-pro = 7×0.75 + 3×1.50 = **$9.75（¥65.33）**；flash-1017 = 7×0.75 + 3×3.00 = **$14.25（¥95.48）**
- **50M token/月（35M in + 15M out）**：chat = **$23.75（¥159.13）**；v4-pro = **$48.75（¥326.63）**；flash-1017 = **$71.25（¥477.38）**

> [!COST]
> 50M 月用量下 chat 与 v4-pro 差 ¥167，flash-1017 比 chat 贵 ¥318。输出占比越高差距越拉大——flash-1017 的输出单价是 chat 的 3 倍，这是路由层必须知道的硬约束。

## 生产级 70/20/10 混合路由代码

统一走 ChipperAI（chipperai.com）的 OpenAI 兼容端点，单 Key 覆盖 451 个模型、按 1:6.7 透明结算；model 字段是唯一切换面，零改造。复杂度分流用两级规则：先按任务类型标记（generate/code/reason），再按 token 预算兜底。以下是 TypeScript/Node.js 路由核心：

```typescript title="router.ts"
// ChipperAI 单 Key 跨厂商路由：OpenAI 兼容端点
import OpenAI from "openai";

const client = new OpenAI({
  baseURL: "https://chipperai.com/v1",
  apiKey: process.env.CHIPPER_KEY!,
});

type Tier = "cheap" | "mid" | "pro";
const MODELS: Record<Tier, string> = {
  cheap: "deepseek-chat",          // 批处理/低复杂度
  mid:   "deepseek-r1",            // 显式推理链
  pro:   "deepseek-v4-pro",        // Agent/重架构
};

function classify(prompt: string, estOutTokens: number): Tier {
  if (estOutTokens > 4000) return "pro";                       // 长输出兜底
  if (/重构|架构|agent|多步|debug/i.test(prompt)) return "pro"; // 复杂任务
  if (/证明|推导|数学|review/i.test(prompt)) return "mid";      // 需思考链
  return "cheap";                                              // 其余 70%
}

// 目标配比校准：默认即 70/20/10，超额时降级 mid→cheap
async function route(prompt: string, opts: { estOut?: number } = {}) {
  let tier = classify(prompt, opts.estOut ?? 512);
  const tier = forcedDowngrade ? "cheap" : classify(...);
  const res = await client.chat.completions.create({
    model: MODELS[tier],
    messages: [{ role: "user", content: prompt }],
    stream: true,
  });
  return res;
}
```

> [!TIP]
> 分流比例在路由层做统计而非硬编码：记录每条请求的 tier 分布，超过 10% pro 档就把阈值收紧一档。想先验证单价与延迟，直接进 [ChipperAI Studio 在线实测台](https://chipperai.com/studio/) 同屏跑 1v1v1 对比。

切模型不需要改任何调用方——`MODELS` 表换一个 ID 即可。如果之后 flash-1017 的多模态能力入目录，同样只改 `pro` 档的映射。账单侧建议定期跑一遍 [Token 成本计算器](https://chipperai.com/tools/cost-calculator/) 核对 token 量，再用 [防注水自测工具](https://chipperai.com/tools/inflation-checker/) 抽查输出是否有注水重试。

- [ ] 复杂度分类器覆盖你的三类真实任务
- [ ] pro 档占比监控阈值设
