# Drop-In IDE & Desktop Client Configs (451 Audited Models)

> Interactive Generator (Zero Signup): [ChipperAI IDE Config Generator](https://chipperai.com/tools/config-generator/?utm_source=github&utm_medium=configs&utm_campaign=ide-guide)
> Interactive 34-Endpoint Browser Playground: [https://chipperai.com/zh/api-reference/](https://chipperai.com/zh/api-reference/?utm_source=github&utm_medium=configs&utm_campaign=ide-guide)

## 1. Base URL Matrix (Zero Double-`/v1` Pitfalls)

| Client / SDK | Base URL | Auth Header | Notes |
| :--- | :--- | :--- | :--- |
| **Claude Code CLI / Anthropic SDK** | `https://chipperai.com` | `x-api-key` / `ANTHROPIC_AUTH_TOKEN` | **DO NOT append `/v1`** — preserves native Prompt Caching |
| **Cursor / Cline / Roo Code / OpenAI SDK** | `https://chipperai.com/v1` | `Authorization: Bearer sk-...` | All 451 models, SSE zero-buffer streaming |
| **Google Gemini SDK (`@google/genai`)** | `https://chipperai.com/v1beta` | `x-goog-api-key: sk-...` | Native `:generateContent` & `:streamGenerateContent?alt=sse` |
| **Cherry Studio** | `https://chipperai.com` | `Authorization: Bearer sk-...` | Auto-fetches full `/v1/models` list |
| **Midjourney / Suno Async Proxy** | `https://chipperai.com` | `Authorization: Bearer sk-...` | `/mj/submit/*`, `/suno/submit/*` with fixed ModelPrice |

## 2. Claude Code CLI (macOS / Linux / WSL)

```bash
export ANTHROPIC_BASE_URL="https://chipperai.com"
export ANTHROPIC_AUTH_TOKEN="sk-your-chipperai-key"
claude --model claude-sonnet-4-6
```

## 3. Cursor IDE

1. Open `Cursor Settings` -> `Models` -> toggle **Override OpenAI Base URL**.
2. Set Base URL to `https://chipperai.com/v1` and enter your `sk-...` API Key.
3. Add custom model IDs: `claude-sonnet-4-6`, `claude-opus-5-5`, `gpt-5.4`, `gemini-4-argon`, `deepseek-v4-pro`.

## 4. Cline / Roo Code (VS Code)

```json
{
  "apiProvider": "openai",
  "openAiBaseUrl": "https://chipperai.com/v1",
  "openAiApiKey": "sk-your-chipperai-key",
  "openAiModelId": "claude-sonnet-4-6"
}
```

## 5. Cherry Studio

- **Provider Type**: OpenAI (or Anthropic for native `/v1/messages`)
- **API Host**: `https://chipperai.com`
- **API Key**: `sk-your-chipperai-key`
- Click **Manage Models** to sync all 451 audited models (with 25 unpriced `$60` traps automatically quarantined).
