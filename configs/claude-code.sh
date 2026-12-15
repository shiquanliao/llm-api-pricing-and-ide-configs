#!/usr/bin/env bash
# =============================================================================
# Claude Code CLI & Native Anthropic SDK — Zero-Pitfall Setup (ChipperAI)
# Interactive API Studio & 34 Endpoints: https://chipperai.com/zh/api-reference/?utm_source=github&utm_medium=config&utm_campaign=claude-code-sh
# Free IDE Config Generator:            https://chipperai.com/tools/config-generator/?utm_source=github&utm_medium=config&utm_campaign=claude-code-sh
# =============================================================================
# CRITICAL RULE: NEVER append `/v1` to ANTHROPIC_BASE_URL!
# The Anthropic SDK appends `/v1/messages` automatically; adding `/v1` causes HTTP 404 `/v1/v1/messages`.

export ANTHROPIC_BASE_URL="https://chipperai.com"
export ANTHROPIC_AUTH_TOKEN="sk-your-chipperai-key"

# Optional: also configure OpenAI-compatible CLI tools (Codex / Aider / Python SDK)
export OPENAI_BASE_URL="https://chipperai.com/v1"
export OPENAI_API_KEY="sk-your-chipperai-key"

# Optional: native Google Gemini SDK (@google/genai / google-genai)
export GOOGLE_GEMINI_BASE_URL="https://chipperai.com"

echo "Configured ANTHROPIC_BASE_URL=$ANTHROPIC_BASE_URL (Prompt Caching & Extended Thinking intact)"
echo "Quick verify (zero key needed): curl -sS https://chipperai.com/api/status"
echo "Run Claude Code:                claude --model claude-sonnet-4-6"
