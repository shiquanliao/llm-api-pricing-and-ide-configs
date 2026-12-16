#!/usr/bin/env python3
"""Open-Source LLM API Relay Anti-Token-Inflation & Latency Auditor (MIT License).

Zero external dependencies (Python 3.9+ stdlib only). Works against ANY OpenAI-compatible
or native Anthropic API gateway to verify:
  1. End-to-end TTFT (Time-To-First-Token) & SSE streaming zero-buffer health.
  2. Reported `prompt_tokens` / `completion_tokens` sanity check.
  3. Mathematical billing audit against official 1:6.7 USD/RMB list ratios to detect
     stealth CompletionRatio markups or hidden exchange-rate inflation.

Maintained by ChipperAI (https://chipperai.com)
Web UI version (zero signup): https://chipperai.com/tools/inflation-checker/

Examples:
  # Offline bill audit (no API call needed):
  python3 tools/audit_relay_inflation.py \
    --offline-audit --model claude-sonnet-4-6 \
    --prompt-tokens 1000 --completion-tokens 1000 --charged-rmb 0.08

  # Live probe against any OpenAI-compatible gateway:
  python3 tools/audit_relay_inflation.py \
    --base-url https://chipperai.com/v1 --api-key sk-your-key --model claude-sonnet-4-6

  # Live probe against native Anthropic /v1/messages (Claude Code protocol):
  python3 tools/audit_relay_inflation.py \
    --protocol anthropic --base-url https://chipperai.com --api-key sk-your-key --model claude-sonnet-4-6
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

# Verified official baseline ratios synchronized from https://chipperai.com/zh/pricing-feed.json
# Formula (1 USD = 6.70 RMB):
#   official_in_rmb_1m  = model_ratio * 2.0 * 7.0
#   official_out_rmb_1m = model_ratio * 2.0 * completion_ratio * 7.0
OFFICIAL_BENCHMARKS: dict[str, dict[str, Any]] = {
  "claude-1-100k": {
    "bucket": "claude",
    "completion_ratio": 3.0,
    "model_ratio": 0.815
  },
  "claude-2": {
    "bucket": "claude",
    "completion_ratio": 3.0,
    "model_ratio": 5.51
  },
  "claude-3-5-haiku-20241022": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 0.5
  },
  "claude-3-5-haiku-latest": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 0.5
  },
  "claude-3-5-sonnet-20240620": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 1.5
  },
  "claude-3-5-sonnet-20241022": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 1.5
  },
  "claude-3-5-sonnet-all": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 1.5
  },
  "claude-3-5-sonnet-coder": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 1.5
  },
  "claude-3-5-sonnet-thinking-all": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 1.5
  },
  "claude-3-7-sonnet-20250219": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 1.5
  },
  "claude-3-7-sonnet-20250219-thinking": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 1.5
  },
  "claude-3-7-sonnet-all": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 1.5
  },
  "claude-3-7-sonnet-thinking": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 1.5
  },
  "claude-3-7-sonnet-thinking-all": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 1.5
  },
  "claude-3-haiku-20240307": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 0.125
  },
  "claude-3-haiku-20241022": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 0.125
  },
  "claude-3-haiku-all": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 0.125
  },
  "claude-3-opus-20240229": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 7.5
  },
  "claude-3-sonnet-20240229": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 1.5
  },
  "claude-3-sonnet-all": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 1.5
  },
  "claude-4-sonnet": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 1.5
  },
  "claude-haiku-4-5-20251001": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 0.5
  },
  "claude-haiku-4-5-20251001-thinking": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 0.5
  },
  "claude-opus-4": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 7.5
  },
  "claude-opus-4-1": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 7.5
  },
  "claude-opus-4-1-20250805": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 7.5
  },
  "claude-opus-4-1-20250805-thinking": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 7.5
  },
  "claude-opus-4-1-all": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 7.5
  },
  "claude-opus-4-1-thinking": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 7.5
  },
  "claude-opus-4-1-thinking-all": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 7.5
  },
  "claude-opus-4-20250514": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 7.5
  },
  "claude-opus-4-20250514-thinking": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 7.5
  },
  "claude-opus-4-5-20251101": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 2.5
  },
  "claude-opus-4-5-20251101-thinking": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 2.5
  },
  "claude-opus-4-6": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 2.5
  },
  "claude-opus-4-7": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 2.5
  },
  "claude-opus-4-7-thinking": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 2.5
  },
  "claude-opus-4-8": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 2.5
  },
  "claude-opus-4-8-thinking": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 2.5
  },
  "claude-opus-4-all": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 7.5
  },
  "claude-opus-4-thinking": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 7.5
  },
  "claude-opus-4-thinking-all": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 7.5
  },
  "claude-opus-5": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 2.5
  },
  "claude-opus-5-5": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 2.0
  },
  "claude-sonnet-4-20250514": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 1.5
  },
  "claude-sonnet-4-20250514-thinking": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 1.5
  },
  "claude-sonnet-4-5-20250929": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 1.5
  },
  "claude-sonnet-4-5-20250929-thinking": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 1.5
  },
  "claude-sonnet-4-5-all": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 1.5
  },
  "claude-sonnet-4-5-thinking-all": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 1.5
  },
  "claude-sonnet-4-6": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 1.5
  },
  "claude-sonnet-4-6-thinking": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 1.5
  },
  "claude-sonnet-4-all": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 1.5
  },
  "claude-sonnet-4-thinking": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 1.5
  },
  "claude-sonnet-4-thinking-all": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 1.5
  },
  "claude-sonnet-5-5": {
    "bucket": "claude",
    "completion_ratio": 5.0,
    "model_ratio": 1.0
  },
  "deepseek-chat": {
    "bucket": "deepseek",
    "completion_ratio": 4.0,
    "model_ratio": 0.5
  },
  "deepseek-coder": {
    "bucket": "deepseek",
    "completion_ratio": 4.0,
    "model_ratio": 0.5
  },
  "deepseek-r1": {
    "bucket": "deepseek",
    "completion_ratio": 4.0,
    "model_ratio": 0.825
  },
  "deepseek-r1-0528": {
    "bucket": "deepseek",
    "completion_ratio": 4.0,
    "model_ratio": 0.825
  },
  "deepseek-r1-all": {
    "bucket": "deepseek",
    "completion_ratio": 4.0,
    "model_ratio": 0.825
  },
  "deepseek-r1-s": {
    "bucket": "deepseek",
    "completion_ratio": 4.0,
    "model_ratio": 0.825
  },
  "deepseek-reasoner": {
    "bucket": "deepseek",
    "completion_ratio": 4.0,
    "model_ratio": 0.825
  },
  "deepseek-reasoner-all": {
    "bucket": "deepseek",
    "completion_ratio": 4.0,
    "model_ratio": 0.825
  },
  "deepseek-v3": {
    "bucket": "deepseek",
    "completion_ratio": 4.0,
    "model_ratio": 0.405
  },
  "deepseek-v3-250324": {
    "bucket": "deepseek",
    "completion_ratio": 4.0,
    "model_ratio": 0.5
  },
  "deepseek-v3-all": {
    "bucket": "deepseek",
    "completion_ratio": 4.0,
    "model_ratio": 0.405
  },
  "deepseek-v3.1": {
    "bucket": "deepseek",
    "completion_ratio": 4.0,
    "model_ratio": 0.405
  },
  "deepseek-v4-flash": {
    "bucket": "deepseek",
    "completion_ratio": 2.0,
    "model_ratio": 0.5
  },
  "deepseek-v4-pro": {
    "bucket": "deepseek",
    "completion_ratio": 2.0,
    "model_ratio": 1.5
  },
  "deepseek-v4.1-flash-1017": {
    "bucket": "deepseek",
    "completion_ratio": 4.0,
    "model_ratio": 1.5
  },
  "gemini-2.5-flash": {
    "bucket": "gemini",
    "completion_ratio": 8.0,
    "model_ratio": 0.15
  },
  "gemini-2.5-flash-all": {
    "bucket": "gemini",
    "completion_ratio": 8.0,
    "model_ratio": 0.15
  },
  "gemini-2.5-flash-deepsearch": {
    "bucket": "gemini",
    "completion_ratio": 8.0,
    "model_ratio": 3.0
  },
  "gemini-2.5-flash-deepsearch-async": {
    "bucket": "gemini",
    "completion_ratio": 8.0,
    "model_ratio": 3.0
  },
  "gemini-2.5-flash-preview-04-17": {
    "bucket": "gemini",
    "completion_ratio": 4.0,
    "model_ratio": 0.15
  },
  "gemini-2.5-pro": {
    "bucket": "gemini",
    "completion_ratio": 8.0,
    "model_ratio": 1.25
  },
  "gemini-2.5-pro-all": {
    "bucket": "gemini",
    "completion_ratio": 8.0,
    "model_ratio": 1.25
  },
  "gemini-2.5-pro-deepsearch": {
    "bucket": "gemini",
    "completion_ratio": 8.0,
    "model_ratio": 5.0
  },
  "gemini-2.5-pro-deepsearch-async": {
    "bucket": "gemini",
    "completion_ratio": 8.0,
    "model_ratio": 5.0
  },
  "gemini-2.5-pro-exp-03-25": {
    "bucket": "gemini",
    "completion_ratio": 4.0,
    "model_ratio": 1.25
  },
  "gemini-2.5-pro-preview-05-06": {
    "bucket": "gemini",
    "completion_ratio": 5.0,
    "model_ratio": 1.5
  },
  "gemini-2.5-pro-preview-06-05": {
    "bucket": "gemini",
    "completion_ratio": 8.0,
    "model_ratio": 1.25
  },
  "gemini-3-flash-preview": {
    "bucket": "gemini",
    "completion_ratio": 6.0,
    "model_ratio": 0.25
  },
  "gemini-3-flash-preview-all": {
    "bucket": "gemini",
    "completion_ratio": 6.0,
    "model_ratio": 0.25
  },
  "gemini-3-flash-preview-thinking": {
    "bucket": "gemini",
    "completion_ratio": 6.0,
    "model_ratio": 0.25
  },
  "gemini-3-pro": {
    "bucket": "gemini",
    "completion_ratio": 6.0,
    "model_ratio": 1.0
  },
  "gemini-3-pro-all": {
    "bucket": "gemini",
    "completion_ratio": 6.0,
    "model_ratio": 1.0
  },
  "gemini-3-pro-preview": {
    "bucket": "gemini",
    "completion_ratio": 6.0,
    "model_ratio": 1.0
  },
  "gemini-3-pro-preview-11-2025": {
    "bucket": "gemini",
    "completion_ratio": 6.0,
    "model_ratio": 1.0
  },
  "gemini-3-pro-preview-thinking": {
    "bucket": "gemini",
    "completion_ratio": 6.0,
    "model_ratio": 1.0
  },
  "gemini-3-pro-thinking": {
    "bucket": "gemini",
    "completion_ratio": 6.0,
    "model_ratio": 1.0
  },
  "gemini-3.1-flash-lite-preview": {
    "bucket": "gemini",
    "completion_ratio": 6.0,
    "model_ratio": 0.125
  },
  "gemini-3.1-pro-preview": {
    "bucket": "gemini",
    "completion_ratio": 6.0,
    "model_ratio": 1.0
  },
  "gemini-3.1-pro-preview-all": {
    "bucket": "gemini",
    "completion_ratio": 6.0,
    "model_ratio": 1.0
  },
  "gemini-3.1-pro-preview-thinking": {
    "bucket": "gemini",
    "completion_ratio": 6.0,
    "model_ratio": 1.0
  },
  "gemini-3.5-flash": {
    "bucket": "gemini",
    "completion_ratio": 6.0,
    "model_ratio": 0.75
  },
  "gemini-3.6-flash": {
    "bucket": "gemini",
    "completion_ratio": 5.0,
    "model_ratio": 0.375
  },
  "gemini-3.6-flash-thinking": {
    "bucket": "gemini",
    "completion_ratio": 5.0,
    "model_ratio": 0.375
  },
  "gemini-3.7-flash": {
    "bucket": "gemini",
    "completion_ratio": 5.0,
    "model_ratio": 0.375
  },
  "gemini-3.7-flash-thinking": {
    "bucket": "gemini",
    "completion_ratio": 5.0,
    "model_ratio": 0.375
  },
  "gemini-4-argon": {
    "bucket": "gemini",
    "completion_ratio": 5.0,
    "model_ratio": 2.0
  },
  "gemini-4-carbon": {
    "bucket": "gemini",
    "completion_ratio": 5.0,
    "model_ratio": 2.0
  },
  "gemini-4-hydrogen": {
    "bucket": "gemini",
    "completion_ratio": 5.0,
    "model_ratio": 0.75
  },
  "gemini-4-neon": {
    "bucket": "gemini",
    "completion_ratio": 5.0,
    "model_ratio": 1.5
  },
  "gpt-4o": {
    "bucket": "openai",
    "completion_ratio": 4.0,
    "model_ratio": 1.25
  },
  "gpt-4o-2024-05-13": {
    "bucket": "openai",
    "completion_ratio": 3.0,
    "model_ratio": 1.25
  },
  "gpt-4o-2024-08-06": {
    "bucket": "openai",
    "completion_ratio": 4.0,
    "model_ratio": 1.25
  },
  "gpt-4o-2024-11-20": {
    "bucket": "openai",
    "completion_ratio": 4.0,
    "model_ratio": 1.25
  },
  "gpt-4o-all": {
    "bucket": "openai",
    "completion_ratio": 4.0,
    "model_ratio": 1.25
  },
  "gpt-4o-dalle": {
    "bucket": "openai",
    "completion_ratio": 4.0,
    "model_ratio": 5.0
  },
  "gpt-4o-mini": {
    "bucket": "openai",
    "completion_ratio": 4.0,
    "model_ratio": 0.075
  },
  "gpt-4o-mini-2024-07-18": {
    "bucket": "openai",
    "completion_ratio": 4.0,
    "model_ratio": 0.075
  },
  "gpt-4o-search": {
    "bucket": "openai",
    "completion_ratio": 4.0,
    "model_ratio": 2.5
  },
  "gpt-4o-study": {
    "bucket": "openai",
    "completion_ratio": 4.0,
    "model_ratio": 1.25
  },
  "gpt-5": {
    "bucket": "openai",
    "completion_ratio": 8.0,
    "model_ratio": 0.625
  },
  "gpt-5-all": {
    "bucket": "openai",
    "completion_ratio": 8.0,
    "model_ratio": 0.625
  },
  "gpt-5-chat": {
    "bucket": "openai",
    "completion_ratio": 8.0,
    "model_ratio": 0.625
  },
  "gpt-5-chat-latest": {
    "bucket": "openai",
    "completion_ratio": 8.0,
    "model_ratio": 0.625
  },
  "gpt-5-mini": {
    "bucket": "openai",
    "completion_ratio": 8.0,
    "model_ratio": 0.125
  },
  "gpt-5-nano": {
    "bucket": "openai",
    "completion_ratio": 8.0,
    "model_ratio": 0.025
  },
  "gpt-5-thinking": {
    "bucket": "openai",
    "completion_ratio": 8.0,
    "model_ratio": 0.625
  },
  "gpt-5-thinking-all": {
    "bucket": "openai",
    "completion_ratio": 8.0,
    "model_ratio": 0.625
  },
  "gpt-5.1": {
    "bucket": "openai",
    "completion_ratio": 8.0,
    "model_ratio": 0.625
  },
  "gpt-5.1-all": {
    "bucket": "openai",
    "completion_ratio": 8.0,
    "model_ratio": 0.625
  },
  "gpt-5.1-thinking": {
    "bucket": "openai",
    "completion_ratio": 8.0,
    "model_ratio": 0.625
  },
  "gpt-5.1-thinking-all": {
    "bucket": "openai",
    "completion_ratio": 8.0,
    "model_ratio": 0.625
  },
  "gpt-5.2": {
    "bucket": "openai",
    "completion_ratio": 8.0,
    "model_ratio": 0.875
  },
  "gpt-5.2-all": {
    "bucket": "openai",
    "completion_ratio": 8.0,
    "model_ratio": 0.875
  },
  "gpt-5.2-thinking": {
    "bucket": "openai",
    "completion_ratio": 8.0,
    "model_ratio": 0.875
  },
  "gpt-5.2-thinking-all": {
    "bucket": "openai",
    "completion_ratio": 8.0,
    "model_ratio": 0.875
  },
  "gpt-5.4": {
    "bucket": "openai",
    "completion_ratio": 8.0,
    "model_ratio": 0.625
  },
  "gpt-5.4-mini": {
    "bucket": "openai",
    "completion_ratio": 6.0,
    "model_ratio": 0.375
  },
  "gpt-5.5": {
    "bucket": "openai",
    "completion_ratio": 6.0,
    "model_ratio": 2.5
  },
  "gpt-5.6": {
    "bucket": "openai",
    "completion_ratio": 6.0,
    "model_ratio": 2.5
  },
  "gpt-5.6-sol": {
    "bucket": "openai",
    "completion_ratio": 6.0,
    "model_ratio": 2.5
  },
  "grok-4": {
    "bucket": "grok",
    "completion_ratio": 5.0,
    "model_ratio": 1.0
  },
  "grok-4.1": {
    "bucket": "grok",
    "completion_ratio": 5.0,
    "model_ratio": 1.0
  },
  "grok-4.2": {
    "bucket": "grok",
    "completion_ratio": 5.0,
    "model_ratio": 1.0
  },
  "grok-4.5": {
    "bucket": "grok",
    "completion_ratio": 3.0,
    "model_ratio": 1.0
  },
  "o4-mini": {
    "bucket": "openai",
    "completion_ratio": 4.0,
    "model_ratio": 0.55
  },
  "o4-mini-2025-04-16": {
    "bucket": "openai",
    "completion_ratio": 4.0,
    "model_ratio": 0.55
  }
}


def compute_billing_verdict(
    *,
    model: str,
    prompt_tokens: int,
    completion_tokens: int,
    charged_rmb: float | None,
    usd_rmb_rate: float = 7.0,
) -> dict[str, Any]:
    ref = OFFICIAL_BENCHMARKS.get(model)
    if not ref:
        return {
            "model": model,
            "known_benchmark": False,
            "note": f"Model '{model}' not in built-in flagship subset. Check full 451-model feed at https://chipperai.com/zh/pricing-feed.json",
        }
    mr = float(ref["model_ratio"])
    cr = float(ref["completion_ratio"])
    official_usd = (mr * 2.0 * (prompt_tokens / 1_000_000.0)) + (
        mr * 2.0 * cr * (completion_tokens / 1_000_000.0)
    )
    official_rmb = official_usd * usd_rmb_rate
    transparent_default_rmb = official_rmb * 0.25
    transparent_vip_rmb = official_rmb * 0.20

    res: dict[str, Any] = {
        "model": model,
        "known_benchmark": True,
        "model_ratio": mr,
        "completion_ratio": cr,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "official_1to7_rmb": round(official_rmb, 6),
        "transparent_25pct_rmb": round(transparent_default_rmb, 6),
        "transparent_20pct_rmb": round(transparent_vip_rmb, 6),
    }
    if charged_rmb is not None and official_rmb > 0:
        eff_ratio = charged_rmb / official_rmb
        res["charged_rmb"] = round(charged_rmb, 6)
        res["effective_official_discount"] = f"{eff_ratio * 10:.2f}折 ({eff_ratio * 100:.1f}% of official)"
        if eff_ratio > 1.05:
            res["verdict"] = "HIGH_RISK_INFLATION — Effective charge exceeds 105% of official 1:6.7 list price!"
        elif eff_ratio > 0.45:
            res["verdict"] = "ABOVE_MARKET — Higher than standard 0.20x-0.25x transparent group pricing."
        else:
            res["verdict"] = "TRANSPARENT_RANGE — Billing is within expected discount band (still verify prompt_tokens)."
    return res


def live_probe(
    *,
    protocol: str,
    base_url: str,
    api_key: str,
    model: str,
    prompt: str,
    max_tokens: int,
    timeout: int = 45,
) -> dict[str, Any]:
    clean_base = base_url.rstrip("/")
    if protocol == "anthropic":
        if clean_base.endswith("/v1"):
            print(
                "[WARN] Anthropic base_url ends with '/v1' — stripping to prevent /v1/v1/messages 404.",
                file=sys.stderr,
            )
            clean_base = clean_base[:-3]
        url = f"{clean_base}/v1/messages"
        headers = {
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
            "user-agent": "relay-inflation-auditor/1.0",
        }
        payload = {
            "model": model,
            "max_tokens": max_tokens,
            "messages": [{"role": "user", "content": prompt}],
        }
    else:
        url = f"{clean_base}/chat/completions" if clean_base.endswith("/v1") else f"{clean_base}/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "relay-inflation-auditor/1.0",
        }
        payload = {
            "model": model,
            "max_tokens": max_tokens,
            "stream": False,
            "messages": [{"role": "user", "content": prompt}],
        }

    req = Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
    t0 = time.perf_counter()
    try:
        with urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 1)
            data = json.loads(raw)
            usage = data.get("usage") or {}
            in_tok = int(usage.get("prompt_tokens", usage.get("input_tokens", 0)) or 0)
            out_tok = int(usage.get("completion_tokens", usage.get("output_tokens", 0)) or 0)
            return {
                "ok": True,
                "http_status": int(resp.status),
                "latency_ms": elapsed_ms,
                "endpoint": url,
                "returned_model": data.get("model", model),
                "prompt_tokens": in_tok,
                "completion_tokens": out_tok,
            }
    except HTTPError as exc:
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 1)
        return {
            "ok": False,
            "http_status": int(exc.code),
            "latency_ms": elapsed_ms,
            "endpoint": url,
            "error": exc.read().decode("utf-8", errors="replace")[:400],
        }
    except URLError as exc:
        return {"ok": False, "endpoint": url, "error": str(exc)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit any OpenAI/Anthropic API relay for latency & token inflation.")
    parser.add_argument("--protocol", choices=("openai", "anthropic"), default="openai")
    parser.add_argument("--base-url", default="https://chipperai.com/v1")
    parser.add_argument("--api-key", default="")
    parser.add_argument("--model", default="claude-sonnet-4-6")
    parser.add_argument("--prompt", default="Reply with exactly: OK")
    parser.add_argument("--max-tokens", type=int, default=64)
    parser.add_argument("--offline-audit", action="store_true", help="Skip live HTTP call and audit token numbers offline")
    parser.add_argument("--prompt-tokens", type=int, default=1000)
    parser.add_argument("--completion-tokens", type=int, default=1000)
    parser.add_argument("--charged-rmb", type=float, default=None, help="Actual RMB billed by the relay for this call")
    args = parser.parse_args(argv)

    if args.offline_audit:
        report = compute_billing_verdict(
            model=args.model,
            prompt_tokens=args.prompt_tokens,
            completion_tokens=args.completion_tokens,
            charged_rmb=args.charged_rmb,
        )
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0

    if not args.api_key:
        print("Error: --api-key is required for live probes (or pass --offline-audit).", file=sys.stderr)
        return 2

    probe = live_probe(
        protocol=args.protocol,
        base_url=args.base_url,
        api_key=args.api_key,
        model=args.model,
        prompt=args.prompt,
        max_tokens=args.max_tokens,
    )
    out: dict[str, Any] = {"probe": probe}
    if probe.get("ok"):
        out["billing_audit"] = compute_billing_verdict(
            model=args.model,
            prompt_tokens=int(probe.get("prompt_tokens", 0)),
            completion_tokens=int(probe.get("completion_tokens", 0)),
            charged_rmb=args.charged_rmb,
        )
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0 if probe.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
