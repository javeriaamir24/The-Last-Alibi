"""
Central Grok/Groq API Client & JSON Recovery Service for The Last Alibi.
Preserves all existing interrogation, evidence analysis, hint, evaluation,
and report capabilities while adding robust JSON extraction, timeout handling,
and bounded retry support for story generation.
"""

import json
import logging
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    from dotenv import load_dotenv
except ImportError:
    def load_dotenv(*args, **kwargs):
        return False

logger = logging.getLogger(__name__)

ENV_PATHS = [
    Path(__file__).resolve().parent.parent / ".env",
    Path(__file__).resolve().parent.parent.parent / ".env",
    Path(".env"),
]


def reload_environment() -> None:
    for ep in ENV_PATHS:
        if ep.exists():
            load_dotenv(ep, override=True)


reload_environment()

import time

DEFAULT_GROQ_BASE_URL = "https://api.groq.com/openai/v1"
DEFAULT_GROQ_MODEL = "openai/gpt-oss-120b"
GROQ_FALLBACK_MODELS = ["openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b"]
API_TIMEOUT_SECONDS = 25.0


def get_ai_credentials() -> tuple[Optional[str], str, str, str]:
    reload_environment()
    api_key = os.getenv("GROQ_API_KEY") or os.getenv("GROK_API_KEY") or os.getenv("XAI_API_KEY")
    if api_key:
        api_key = api_key.strip()
        if api_key in ("", "MY_GROQ_API_KEY", "MY_GROK_API_KEY", "your_groq_api_key_here", "None"):
            api_key = None

    model = (os.getenv("GROQ_MODEL") or DEFAULT_GROQ_MODEL).strip()
    base_url = (os.getenv("GROQ_BASE_URL") or DEFAULT_GROQ_BASE_URL).strip()
    if not api_key:
        return None, model, base_url, "unconfigured"

    provider = "xAI Grok" if "x.ai" in base_url else "Groq (OpenAI-Compatible)"
    return api_key, model, base_url, provider


def get_xai_credentials() -> tuple[Optional[str], str, str]:
    api_key, model, base_url, _ = get_ai_credentials()
    return api_key, model, base_url


def is_grok_configured() -> bool:
    api_key, _, _, _ = get_ai_credentials()
    return bool(api_key)


def get_client(timeout: float = API_TIMEOUT_SECONDS):
    api_key, _, base_url, _ = get_ai_credentials()
    if not api_key:
        return None
    try:
        from openai import OpenAI
        return OpenAI(api_key=api_key, base_url=base_url, timeout=timeout)
    except ImportError:
        logger.error("openai Python package is not installed.")
        return None


def extract_json_object(raw_text: str) -> Optional[Dict[str, Any]]:
    """Recovers a JSON object from markdown fences or prose-wrapped LLM output."""
    if not raw_text:
        return None
    text = raw_text.strip()
    # Strip markdown code fences if present
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text)
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end <= start:
        return None
    candidate = text[start:end + 1]
    try:
        return json.loads(candidate)
    except json.JSONDecodeError:
        # Remove trailing commas before } or ] as a common LLM JSON glitch
        cleaned = re.sub(r",\s*([}\]])", r"\1", candidate)
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            return None


def call_grok_json(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.75,
    max_tokens: int = 1200,
    timeout: float = 25.0,
    max_attempts: int = 2,
) -> Dict[str, Any]:
    """
    Executes a structured JSON completion with:
    - json_object response_format
    - exponential backoff on 429 rate limits / transient errors
    - automatic model rotation on Groq when a configured model hits OTPM/429
    """
    api_key, configured_model, base_url, provider = get_ai_credentials()
    if not api_key:
        return {"success": False, "ai_available": False, "data": None, "error": "No GROQ_API_KEY / XAI_API_KEY configured."}
    client = get_client(timeout=timeout)
    if not client:
        return {"success": False, "ai_available": False, "data": None, "error": "OpenAI client unavailable."}

    # Build ordered candidate model list; if on Groq and configured model is qwen3 (1000 OTPM cap),
    # prefer openai/gpt-oss-120b / 20b first for multi-stage JSON generation while keeping configured_model as fallback.
    candidates: List[str] = []
    if "groq.com" in base_url and "qwen3" in configured_model.lower():
        candidates.extend([m for m in GROQ_FALLBACK_MODELS if m != configured_model])
        candidates.append(configured_model)
    else:
        candidates.append(configured_model)
        if "groq.com" in base_url:
            candidates.extend([m for m in GROQ_FALLBACK_MODELS if m != configured_model])

    last_error = "Unknown AI error"
    t_start = time.time()
    attempts_used = 0

    for attempt in range(max_attempts):
        model_to_use = candidates[min(attempt, len(candidates) - 1)]
        attempts_used += 1
        try:
            create_kwargs: Dict[str, Any] = {
                "model": model_to_use,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "temperature": temperature,
                "max_tokens": max_tokens,
                "response_format": {"type": "json_object"},
                "timeout": timeout,
            }
            # gpt-oss reasoning models exhaust max_tokens on internal reasoning unless effort is capped
            if "gpt-oss" in model_to_use.lower():
                create_kwargs["reasoning_effort"] = "low"
            res = client.chat.completions.create(**create_kwargs)
            raw = (res.choices[0].message.content or "").strip() if res.choices else ""
            parsed = extract_json_object(raw)
            if parsed is not None:
                return {
                    "success": True,
                    "ai_available": True,
                    "data": parsed,
                    "provider": provider,
                    "model": model_to_use,
                    "attempts": attempts_used,
                    "duration_seconds": round(time.time() - t_start, 3),
                }
            last_error = f"{model_to_use} returned non-JSON or malformed JSON output."
            logger.warning(f"JSON parse failed on {model_to_use} (attempt {attempts_used})")
        except Exception as exc:
            last_error = str(exc)
            logger.warning(f"Grok JSON call failed on {model_to_use} (attempt {attempts_used}): {last_error[:200]}")

        # Exponential backoff before retry (skip sleep after final attempt)
        if attempt + 1 < max_attempts:
            backoff = min(4.0, 0.8 * (2 ** attempt))
            time.sleep(backoff)

    return {
        "success": False,
        "ai_available": False,
        "data": None,
        "provider": provider,
        "model": candidates[0],
        "attempts": attempts_used,
        "duration_seconds": round(time.time() - t_start, 3),
        "error": last_error,
    }
