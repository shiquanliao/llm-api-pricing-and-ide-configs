// Zero-dependency Node.js 18+ Multi-Protocol Examples (OpenAI / Anthropic / Gemini)
const ORIGIN = "https://chipperai.com";
const API_KEY = process.env.CHIPPERAI_API_KEY || "sk-your-chipperai-key";

export async function checkPublicHealth() {
  const res = await fetch(`${ORIGIN}/api/status`);
  return res.json();
}

export async function callOpenAIChat(model = "claude-sonnet-4-6") {
  const res = await fetch(`${ORIGIN}/v1/chat/completions`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${API_KEY}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      model,
      max_tokens: 128,
      messages: [{ role: "user", content: "Reply with exactly: ChipperAI OK" }],
    }),
  });
  return res.json();
}

export async function callAnthropicNative(model = "claude-sonnet-4-6") {
  const res = await fetch(`${ORIGIN}/v1/messages`, {
    method: "POST",
    headers: {
      "x-api-key": API_KEY,
      "anthropic-version": "2023-06-01",
      "content-type": "application/json",
    },
    body: JSON.stringify({
      model,
      max_tokens: 128,
      messages: [{ role: "user", content: "Reply with exactly: Claude OK" }],
    }),
  });
  return res.json();
}

if (import.meta.url === `file://${process.argv[1]}`) {
  checkPublicHealth().then((d) => console.log("Gateway status OK:", Boolean(d?.success ?? d?.data)));
}
