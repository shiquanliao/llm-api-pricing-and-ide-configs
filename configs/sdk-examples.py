"""Multi-Protocol Python SDK Examples — OpenAI, Native Anthropic & Native Gemini.

Install only what you use:
  pip install openai anthropic google-genai
"""

import os

API_KEY = os.environ.get("CHIPPERAI_API_KEY", "sk-your-chipperai-key")
ORIGIN = "https://chipperai.com"


def example_openai_chat() -> None:
    from openai import OpenAI

    client = OpenAI(base_url=f"{ORIGIN}/v1", api_key=API_KEY)
    resp = client.chat.completions.create(
        model="gpt-5.4",
        messages=[{"role": "user", "content": "Reply with exactly: ChipperAI OK"}],
        max_tokens=64,
    )
    print("OpenAI:", resp.choices[0].message.content, resp.usage)


def example_anthropic_native_caching() -> None:
    import anthropic

    # NOTE: Do NOT append /v1 to base_url for Anthropic SDK
    client = anthropic.Anthropic(base_url=ORIGIN, api_key=API_KEY)
    msg = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=128,
        system=[
            {
                "type": "text",
                "text": "You are a principal distributed systems engineer.",
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=[{"role": "user", "content": "Reply with exactly: Claude OK"}],
    )
    print("Anthropic:", msg.content[0].text, msg.usage)


def example_gemini_native() -> None:
    from google import genai

    client = genai.Client(api_key=API_KEY, http_options={"base_url": ORIGIN})
    resp = client.models.generate_content(
        model="gemini-4-argon",
        contents="Reply with exactly: Gemini OK",
    )
    print("Gemini:", resp.text)


if __name__ == "__main__":
    print("Set CHIPPERAI_API_KEY and call example_openai_chat() / example_anthropic_native_caching() / example_gemini_native().")
