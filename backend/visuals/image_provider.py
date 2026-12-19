"""
Image Generation Provider Abstraction for The Last Alibi.
Supports:
- `pollinations` (default, free zero-cost endpoint using `flux` model + deterministic seed)
- `openai` (optional paid provider if OPENAI_API_KEY is configured; dall-e-3 / gpt-image-1)
- `huggingface` (optional Inference API if HF_API_KEY is configured)

Includes timeout handling, bounded retries, exponential backoff, and PIL image validation.
"""

import io
import logging
import os
import time
import urllib.parse
from typing import Any, Dict, Optional

import requests
from PIL import Image

logger = logging.getLogger(__name__)

DEFAULT_IMAGE_PROVIDER = "pollinations"
DEFAULT_IMAGE_MODEL = "flux"
DEFAULT_TIMEOUT = 25.0
DEFAULT_MAX_RETRIES = 2


def get_image_provider_config() -> Dict[str, Any]:
    provider = (os.getenv("IMAGE_PROVIDER") or DEFAULT_IMAGE_PROVIDER).strip().lower()
    model = (os.getenv("IMAGE_MODEL") or DEFAULT_IMAGE_MODEL).strip()
    timeout = float(os.getenv("IMAGE_TIMEOUT_SECONDS") or DEFAULT_TIMEOUT)
    max_retries = int(os.getenv("IMAGE_MAX_RETRIES") or DEFAULT_MAX_RETRIES)
    return {
        "provider": provider,
        "model": model,
        "timeout": timeout,
        "max_retries": max_retries,
    }


def validate_and_normalize_image(raw_bytes: bytes, target_size: Optional[tuple[int, int]] = None) -> Optional[bytes]:
    """Verifies raw bytes decode as a real non-empty image and normalizes to JPEG."""
    if not raw_bytes or len(raw_bytes) < 512:
        return None
    try:
        with Image.open(io.BytesIO(raw_bytes)) as img:
            img.verify()
        with Image.open(io.BytesIO(raw_bytes)) as img:
            rgb = img.convert("RGB")
            if rgb.width < 64 or rgb.height < 64:
                return None
            if target_size:
                rgb = rgb.resize(target_size, Image.Resampling.LANCZOS)
            out = io.BytesIO()
            rgb.save(out, format="JPEG", quality=88, optimize=True)
            return out.getvalue()
    except Exception as exc:
        logger.warning(f"Image validation failed: {exc}")
        return None


def _call_pollinations(prompt: str, width: int, height: int, seed: int, model: str, timeout: float) -> bytes:
    encoded = urllib.parse.quote(prompt[:900], safe="")
    url = (
        f"https://image.pollinations.ai/prompt/{encoded}"
        f"?width={width}&height={height}&model={urllib.parse.quote(model)}&seed={seed}&nologo=true"
    )
    resp = requests.get(url, timeout=timeout, headers={"User-Agent": "TheLastAlibi/1.0"})
    resp.raise_for_status()
    return resp.content


def _call_openai_images(prompt: str, width: int, height: int, model: str, timeout: float) -> bytes:
    api_key = (os.getenv("OPENAI_API_KEY") or "").strip()
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not configured for openai image provider.")
    from openai import OpenAI
    import base64

    client = OpenAI(api_key=api_key, timeout=timeout)
    size = "1024x1024" if width == height else ("1792x1024" if width > height else "1024x1792")
    res = client.images.generate(
        model=model if model.startswith(("dall-e", "gpt-image")) else "dall-e-3",
        prompt=prompt[:3800],
        size=size,
        response_format="b64_json",
        n=1,
    )
    b64 = res.data[0].b64_json
    return base64.b64decode(b64)


def _call_huggingface_images(prompt: str, model: str, timeout: float) -> bytes:
    api_key = (os.getenv("HF_API_KEY") or "").strip()
    if not api_key:
        raise RuntimeError("HF_API_KEY is not configured for huggingface image provider.")
    hf_model = model if "/" in model else "black-forest-labs/FLUX.1-schnell"
    url = f"https://api-inference.huggingface.co/models/{hf_model}"
    resp = requests.post(
        url,
        headers={"Authorization": f"Bearer {api_key}"},
        json={"inputs": prompt[:900]},
        timeout=timeout,
    )
    resp.raise_for_status()
    return resp.content


def generate_image_bytes(
    prompt: str,
    width: int = 512,
    height: int = 512,
    seed: int = 42,
) -> Dict[str, Any]:
    """Generates and validates image bytes with bounded retries & exponential backoff."""
    cfg = get_image_provider_config()
    provider = cfg["provider"]
    model = cfg["model"]
    timeout = cfg["timeout"]
    max_retries = cfg["max_retries"]

    last_error = "Unknown image provider error"
    t0 = time.time()

    for attempt in range(max_retries + 1):
        try:
            if provider == "pollinations":
                raw = _call_pollinations(prompt, width, height, seed, model, timeout)
            elif provider == "openai":
                raw = _call_openai_images(prompt, width, height, model, timeout)
            elif provider == "huggingface":
                raw = _call_huggingface_images(prompt, model, timeout)
            else:
                return {
                    "success": False,
                    "bytes": None,
                    "provider": provider,
                    "model": model,
                    "error": f"Unsupported IMAGE_PROVIDER '{provider}'.",
                }

            normalized = validate_and_normalize_image(raw)
            if normalized:
                return {
                    "success": True,
                    "bytes": normalized,
                    "provider": provider,
                    "model": model,
                    "attempts": attempt + 1,
                    "duration_seconds": round(time.time() - t0, 3),
                    "error": None,
                }
            last_error = "Provider returned invalid or corrupted image bytes."
        except Exception as exc:
            last_error = str(exc)
            logger.warning(f"Image generation attempt {attempt + 1} ({provider}) failed: {last_error[:180]}")
            # Do not retry non-transient billing/auth errors
            if any(code in last_error for code in ("401", "402", "403")):
                break

        if attempt + 1 <= max_retries:
            time.sleep(min(3.0, 0.7 * (2 ** attempt)))

    return {
        "success": False,
        "bytes": None,
        "provider": provider,
        "model": model,
        "attempts": max_retries + 1,
        "duration_seconds": round(time.time() - t0, 3),
        "error": last_error,
    }
