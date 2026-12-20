"""
Dynamic Visual Asset Manager for The Last Alibi.
- Associates every image strictly with (case_id, entity_id, entity_type, image_type).
- Stores image binaries on disk under backend/data/generated_images/<case_id>/
  (never overwrites existing images; strictly isolates cases).
- Persists image metadata in MongoDB `case_images` (with in-memory mirror).
- Supports asynchronous background generation with deduplication locks so page
  refreshes never trigger duplicate generation.
- Preserves classic static 1938 assets when requested or on provider fallback.
"""

import logging
import threading
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from db.mongo_store import get_mongo_store
from visuals.image_provider import generate_image_bytes, get_image_provider_config
from visuals.prompt_builder import (
    PROMPT_VERSION,
    build_case_cover_prompt,
    build_character_prompt,
    build_evidence_prompt,
    build_location_prompt,
    build_style_bible,
    deterministic_seed,
)

logger = logging.getLogger(__name__)

IMAGES_ROOT = Path(__file__).resolve().parent.parent / "data" / "generated_images"

# In-memory registry & per-case generation locks
_MANIFEST_CACHE: Dict[str, Dict[str, Dict[str, Any]]] = {}
_CASE_LOCKS: Dict[str, threading.Lock] = {}
_ACTIVE_THREADS: Dict[str, threading.Thread] = {}
_GLOBAL_LOCK = threading.Lock()


def _get_case_lock(case_id: str) -> threading.Lock:
    with _GLOBAL_LOCK:
        if case_id not in _CASE_LOCKS:
            _CASE_LOCKS[case_id] = threading.Lock()
        return _CASE_LOCKS[case_id]


def _safe_filename(entity_type: str, entity_id: str) -> str:
    clean_id = "".join(c if c.isalnum() or c in ("_", "-") else "_" for c in str(entity_id))
    return f"{entity_type}_{clean_id}.jpg"


def _plan_case_image_specs(case_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Plans story-specific image targets for a case:
    - Case cover
    - Victim portrait
    - Every suspect portrait (unique per suspect)
    - Crime scene + key investigation locations
    - Critical / key physical & documentary evidence (up to 4 items to avoid waste)
    """
    case_id = case_data["case_id"]
    style_bible = build_style_bible(case_data)
    specs: List[Dict[str, Any]] = []

    # 1. Case cover
    specs.append({
        "case_id": case_id,
        "entity_id": "cover",
        "entity_type": "case",
        "image_type": "cover",
        "priority": 1,
        "width": 768,
        "height": 448,
        "prompt": build_case_cover_prompt(case_data, style_bible),
    })

    # 2. Victim portrait
    victim = (case_data.get("story") or {}).get("victim") or {}
    if victim.get("name"):
        specs.append({
            "case_id": case_id,
            "entity_id": "victim",
            "entity_type": "victim",
            "image_type": "portrait",
            "priority": 1,
            "width": 512,
            "height": 640,
            "prompt": build_character_prompt(victim, "victim", case_data, style_bible),
        })

    # 3. Every suspect portrait
    for sid, suspect in (case_data.get("suspects") or {}).items():
        specs.append({
            "case_id": case_id,
            "entity_id": sid,
            "entity_type": "suspect",
            "image_type": "portrait",
            "priority": 1,
            "width": 512,
            "height": 640,
            "prompt": build_character_prompt(suspect, "suspect", case_data, style_bible),
        })

    # 4. Investigation locations (study / crime scene first)
    locs = list((case_data.get("locations") or {}).values())
    locs.sort(key=lambda l: 0 if "study" in str(l.get("id", "")).lower() or "crime" in str(l.get("name", "")).lower() else 1)
    for idx, loc in enumerate(locs[:5]):
        lid = loc["id"]
        specs.append({
            "case_id": case_id,
            "entity_id": lid,
            "entity_type": "location",
            "image_type": "crime_scene" if idx == 0 else "location",
            "priority": 1 if idx == 0 else 2,
            "width": 768,
            "height": 448,
            "prompt": build_location_prompt(loc, case_data, style_bible),
        })

    # 5. Important evidence (prioritize critical clues, cap at 4 to avoid generating minor filler)
    clues = list((case_data.get("clues") or {}).values())
    clues.sort(key=lambda c: 0 if c.get("importance") == "critical" else 1)
    for clue in clues[:4]:
        cid = clue["id"]
        specs.append({
            "case_id": case_id,
            "entity_id": cid,
            "entity_type": "evidence",
            "image_type": "evidence",
            "priority": 3,
            "width": 512,
            "height": 384,
            "prompt": build_evidence_prompt(clue, case_data, style_bible),
        })

    return specs


def _save_metadata(record: Dict[str, Any]) -> None:
    cid = record["case_id"]
    key = f"{record['entity_type']}:{record['entity_id']}"
    _MANIFEST_CACHE.setdefault(cid, {})[key] = record
    mongo = get_mongo_store()
    if mongo.connected:
        mongo.save_image_metadata(record)


def _load_existing_metadata(case_id: str) -> Dict[str, Dict[str, Any]]:
    if case_id in _MANIFEST_CACHE and _MANIFEST_CACHE[case_id]:
        return _MANIFEST_CACHE[case_id]
    mongo = get_mongo_store()
    if mongo.connected:
        docs = mongo.get_case_images_metadata(case_id)
        if docs:
            mapped = {f"{d['entity_type']}:{d['entity_id']}": d for d in docs}
            _MANIFEST_CACHE[case_id] = mapped
            return mapped
    return _MANIFEST_CACHE.setdefault(case_id, {})


def _generate_one_asset(spec: Dict[str, Any]) -> Dict[str, Any]:
    case_id = spec["case_id"]
    entity_type = spec["entity_type"]
    entity_id = spec["entity_id"]
    key = f"{entity_type}:{entity_id}"

    existing = _load_existing_metadata(case_id).get(key)
    filename = _safe_filename(entity_type, entity_id)
    case_dir = IMAGES_ROOT / case_id
    case_dir.mkdir(parents=True, exist_ok=True)
    file_path = case_dir / filename
    image_url = f"/api/images/{case_id}/{filename}"

    # Never overwrite or regenerate an already persisted valid image
    if existing and existing.get("generation_status") == "generated" and file_path.exists():
        return existing
    if file_path.exists() and file_path.stat().st_size > 512:
        cfg = get_image_provider_config()
        rec = {
            "case_id": case_id,
            "entity_id": entity_id,
            "entity_type": entity_type,
            "image_type": spec["image_type"],
            "image_path": str(file_path),
            "image_url": image_url,
            "generation_status": "generated",
            "generation_provider": existing.get("generation_provider", cfg["provider"]) if existing else cfg["provider"],
            "generation_model": existing.get("generation_model", cfg["model"]) if existing else cfg["model"],
            "generation_timestamp": existing.get("generation_timestamp", time.time()) if existing else time.time(),
            "prompt_version": PROMPT_VERSION,
            "seed": deterministic_seed(case_id, entity_id),
        }
        _save_metadata(rec)
        return rec

    seed = deterministic_seed(case_id, entity_id)
    _save_metadata({
        "case_id": case_id,
        "entity_id": entity_id,
        "entity_type": entity_type,
        "image_type": spec["image_type"],
        "image_path": None,
        "image_url": None,
        "generation_status": "generating",
        "generation_provider": get_image_provider_config()["provider"],
        "generation_model": get_image_provider_config()["model"],
        "generation_timestamp": time.time(),
        "prompt_version": PROMPT_VERSION,
        "seed": seed,
    })

    result = generate_image_bytes(
        prompt=spec["prompt"],
        width=spec["width"],
        height=spec["height"],
        seed=seed,
    )

    if result.get("success") and result.get("bytes"):
        file_path.write_bytes(result["bytes"])
        rec = {
            "case_id": case_id,
            "entity_id": entity_id,
            "entity_type": entity_type,
            "image_type": spec["image_type"],
            "image_path": str(file_path),
            "image_url": image_url,
            "generation_status": "generated",
            "generation_provider": result["provider"],
            "generation_model": result["model"],
            "generation_timestamp": time.time(),
            "duration_seconds": result.get("duration_seconds"),
            "prompt_version": PROMPT_VERSION,
            "prompt_preview": spec["prompt"][:220],
            "seed": seed,
        }
        _save_metadata(rec)
        return rec

    # Honest fallback: mark status="fallback" and provider="static_fallback"
    rec = {
        "case_id": case_id,
        "entity_id": entity_id,
        "entity_type": entity_type,
        "image_type": spec["image_type"],
        "image_path": None,
        "image_url": None,
        "generation_status": "fallback",
        "generation_provider": "static_fallback",
        "generation_model": None,
        "generation_timestamp": time.time(),
        "error": result.get("error"),
        "prompt_version": PROMPT_VERSION,
        "seed": seed,
    }
    _save_metadata(rec)
    return rec


def schedule_case_image_generation(
    case_data: Dict[str, Any],
    async_mode: bool = True,
    max_sync_items: int = 0,
) -> Dict[str, Any]:
    """
    Registers pending image records and runs generation asynchronously (or synchronously
    when async_mode=False for deterministic testing).
    """
    case_id = case_data["case_id"]
    specs = _plan_case_image_specs(case_data)
    existing_map = _load_existing_metadata(case_id)

    for spec in specs:
        key = f"{spec['entity_type']}:{spec['entity_id']}"
        if key not in existing_map:
            _save_metadata({
                "case_id": case_id,
                "entity_id": spec["entity_id"],
                "entity_type": spec["entity_type"],
                "image_type": spec["image_type"],
                "image_path": None,
                "image_url": None,
                "generation_status": "pending",
                "generation_provider": get_image_provider_config()["provider"],
                "generation_model": get_image_provider_config()["model"],
                "generation_timestamp": time.time(),
                "prompt_version": PROMPT_VERSION,
                "seed": deterministic_seed(case_id, spec["entity_id"]),
            })

    if not async_mode:
        lock = _get_case_lock(case_id)
        with lock:
            for spec in specs:
                _generate_one_asset(spec)
        return get_case_visual_manifest(case_id)

    if max_sync_items > 0:
        for spec in specs[:max_sync_items]:
            _generate_one_asset(spec)

    # Launch single background worker per case_id
    with _GLOBAL_LOCK:
        active = _ACTIVE_THREADS.get(case_id)
        if active and active.is_alive():
            return get_case_visual_manifest(case_id)

        def _worker():
            lock = _get_case_lock(case_id)
            with lock:
                for spec in specs:
                    try:
                        _generate_one_asset(spec)
                    except Exception as exc:
                        logger.warning(f"Background image worker error ({case_id}/{spec['entity_id']}): {exc}")

        th = threading.Thread(target=_worker, name=f"img_gen_{case_id[:16]}", daemon=True)
        _ACTIVE_THREADS[case_id] = th
        th.start()

    return get_case_visual_manifest(case_id)


def get_case_visual_manifest(case_id: str) -> Dict[str, Any]:
    """Returns a clean, frontend-safe manifest of generated/pending/fallback images."""
    meta_map = _load_existing_metadata(case_id)
    records = list(meta_map.values())
    total = len(records)
    generated = sum(1 for r in records if r.get("generation_status") == "generated")
    fallback = sum(1 for r in records if r.get("generation_status") == "fallback")
    pending = sum(1 for r in records if r.get("generation_status") in ("pending", "generating"))

    overall_status = "idle"
    if total > 0:
        if pending > 0:
            overall_status = "generating"
        elif generated > 0:
            overall_status = "ready"
        else:
            overall_status = "fallback"

    manifest: Dict[str, Any] = {
        "case_id": case_id,
        "status": overall_status,
        "progress": {
            "total": total,
            "generated": generated,
            "fallback": fallback,
            "pending": pending,
        },
        "cover": None,
        "victim": None,
        "suspects": {},
        "locations": {},
        "evidence": {},
    }

    for r in records:
        entry = {
            "image_url": r.get("image_url"),
            "status": r.get("generation_status"),
            "provider": r.get("generation_provider"),
            "model": r.get("generation_model"),
            "image_type": r.get("image_type"),
        }
        etype = r.get("entity_type")
        eid = r.get("entity_id")
        if etype == "case" and eid == "cover":
            manifest["cover"] = entry
        elif etype == "victim":
            manifest["victim"] = entry
        elif etype == "suspect":
            manifest["suspects"][eid] = entry
        elif etype == "location":
            manifest["locations"][eid] = entry
        elif etype == "evidence":
            manifest["evidence"][eid] = entry

    return manifest
