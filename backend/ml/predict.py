"""
Inference Module for the Investigation Pattern Classification Model.
Loads saved Scikit-learn TF-IDF vectorizer and Logistic Regression classifier,
supports single/multi-pattern ranking, and handles low-confidence or unknown inputs.
"""

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

import joblib

logger = logging.getLogger(__name__)

ML_DIR = Path(__file__).resolve().parent
CLASSIFIER_PATH = ML_DIR / "classifier.pkl"
VECTORIZER_PATH = ML_DIR / "vectorizer.pkl"
METRICS_PATH = ML_DIR / "metrics.json"

DEFAULT_CONFIDENCE_THRESHOLD = 0.24

_MODEL_CACHE: Dict[str, Any] = {
    "classifier": None,
    "vectorizer": None,
    "metrics": None,
    "loaded": False,
}


def load_model(force_reload: bool = False) -> bool:
    if _MODEL_CACHE["loaded"] and not force_reload:
        return True
    if not CLASSIFIER_PATH.exists() or not VECTORIZER_PATH.exists():
        _MODEL_CACHE["loaded"] = False
        return False
    try:
        _MODEL_CACHE["classifier"] = joblib.load(CLASSIFIER_PATH)
        _MODEL_CACHE["vectorizer"] = joblib.load(VECTORIZER_PATH)
        if METRICS_PATH.exists():
            _MODEL_CACHE["metrics"] = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
        _MODEL_CACHE["loaded"] = True
        logger.info("Loaded Investigation Pattern Classification Model from disk.")
        return True
    except Exception as exc:
        logger.error(f"Failed to load ML model: {exc}")
        _MODEL_CACHE["loaded"] = False
        return False


def get_model_status() -> Dict[str, Any]:
    loaded = load_model()
    metrics = _MODEL_CACHE.get("metrics") or {}
    return {
        "available": loaded,
        "classifier_exists": CLASSIFIER_PATH.exists(),
        "vectorizer_exists": VECTORIZER_PATH.exists(),
        "classes": list(_MODEL_CACHE["classifier"].classes_) if loaded else [],
        "metrics": {
            "accuracy": metrics.get("accuracy"),
            "precision_macro": metrics.get("precision_macro"),
            "recall_macro": metrics.get("recall_macro"),
            "f1_macro": metrics.get("f1_macro"),
            "f1_weighted": metrics.get("f1_weighted"),
        } if metrics else None,
        "training_info": metrics.get("training_info"),
    }


def predict_pattern(
    text: str,
    top_k: int = 3,
    confidence_threshold: float = DEFAULT_CONFIDENCE_THRESHOLD,
) -> Dict[str, Any]:
    """Classifies an investigation description into learned pattern categories."""
    cleaned = (text or "").strip()
    if len(cleaned) < 6:
        return {
            "success": True,
            "model_available": load_model(),
            "predicted_pattern": "unknown",
            "confidence": 0.0,
            "low_confidence": True,
            "reason": "Input description is too short for reliable pattern classification.",
            "top_predictions": [],
        }

    if not load_model():
        return {
            "success": False,
            "model_available": False,
            "predicted_pattern": "unknown",
            "confidence": 0.0,
            "low_confidence": True,
            "error": "ML model artifacts not found. Run backend/ml/train_model.py first.",
            "top_predictions": [],
        }

    vec = _MODEL_CACHE["vectorizer"].transform([cleaned])
    nnz = int(vec.nnz)
    if nnz == 0:
        return {
            "success": True,
            "model_available": True,
            "predicted_pattern": "unknown",
            "confidence": 0.0,
            "low_confidence": True,
            "reason": "No recognizable investigative terms found in model vocabulary.",
            "top_predictions": [],
        }

    clf = _MODEL_CACHE["classifier"]
    probs = clf.predict_proba(vec)[0]
    classes = [str(c) for c in clf.classes_]
    ranked = sorted(
        [{"pattern": c, "probability": round(float(p), 4)} for c, p in zip(classes, probs)],
        key=lambda x: x["probability"],
        reverse=True,
    )
    top = ranked[0]
    low_conf = top["probability"] < confidence_threshold
    return {
        "success": True,
        "model_available": True,
        "predicted_pattern": "unknown" if low_conf else top["pattern"],
        "best_candidate": top["pattern"],
        "confidence": top["probability"],
        "low_confidence": low_conf,
        "threshold": confidence_threshold,
        "matched_vocab_terms": nnz,
        "top_predictions": ranked[: max(1, top_k)],
    }
