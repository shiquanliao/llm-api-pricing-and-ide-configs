# Dify, n8n, LangChain, Vercel AI SDK & MCP Server Integration

> Full 34-Endpoint OpenAPI 3.1 Spec: [openapi/chipperai-openapi-3.1.json](../openapi/chipperai-openapi-3.1.json)
> Live Playground: [ChipperAI API Reference](https://chipperai.com/en/api-reference/?utm_source=github&utm_medium=configs&utm_campaign=dify-n8n-mcp)

## 1. Dify (OpenAI-API-Compatible Provider)

- **Model Provider**: `OpenAI-API-compatible`
- **API Endpoint URL**: `https://chipperai.com/v1`
- **API Key**: `sk-your-chipperai-key`
- **Recommended Workflow Models**:
  - Planning / Complex Coding: `claude-sonnet-4-6` or `gpt-5.4`
  - High-Throughput Extraction / Routing: `deepseek-chat`, `gemini-2.5-flash`, `claude-haiku-4-5-20251001`
  - RAG Embeddings & Rerank: `text-embedding-3-small`, `bge-reranker-v2-m3`

## 2. n8n (OpenAI Chat Model / HTTP Request Node)

- **Base URL**: `https://chipperai.com/v1`
- **Credential**: OpenAI API Key (`sk-your-chipperai-key`)
- Because all 7 vendor channels (`claude`, `openai`, `gemini`, `deepseek`, `grok`, `cn_and_open`, `fixed_per_call`) are physically fault-isolated, a burst rate-limit on one vendor never cascades across your n8n automation nodes.

## 3. Vercel AI SDK (TypeScript)

```ts
import { createOpenAI } from "@ai-sdk/openai";
import { generateText } from "ai";

const chipper = createOpenAI({
  baseURL: "https://chipperai.com/v1",
  apiKey: process.env.CHIPPERAI_API_KEY,
});

const { text } = await generateText({
  model: chipper("claude-sonnet-4-6"),
  prompt: "Explain 1:6.7 transparent LLM billing in two sentences.",
});
console.log(text);
```
