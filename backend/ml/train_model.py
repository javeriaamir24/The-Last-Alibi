"""
Training Script for the Investigation Pattern Classification Model.
Uses TF-IDF feature extraction + Logistic Regression (Scikit-learn),
stratified train/test split (no leakage), cross-validation sanity check,
and saves artifacts with joblib.
"""

import json
import sys
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split

ML_DIR = Path(__file__).resolve().parent
BACKEND_DIR = ML_DIR.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from ml.evaluation import evaluate_predictions

DATASET_PATH = ML_DIR / "dataset.csv"
CLASSIFIER_PATH = ML_DIR / "classifier.pkl"
VECTORIZER_PATH = ML_DIR / "vectorizer.pkl"
METRICS_PATH = ML_DIR / "metrics.json"


def train(dataset_path: Path | str = DATASET_PATH, test_size: float = 0.25, random_state: int = 42) -> dict:
    df = pd.read_csv(dataset_path)
    df = df.dropna(subset=["text", "label"]).copy()
    df["text"] = df["text"].astype(str).str.strip()
    df["label"] = df["label"].astype(str).str.strip()
    # Deduplicate exact texts prior to split to guarantee zero train/test leakage
    df = df.drop_duplicates(subset=["text"]).reset_index(drop=True)

    X = df["text"].tolist()
    y = df["label"].tolist()
    labels = sorted(set(y))

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )

    vectorizer = TfidfVectorizer(
        lowercase=True,
        stop_words="english",
        ngram_range=(1, 2),
        sublinear_tf=True,
        min_df=1,
        max_features=4500,
    )
    # Fit vectorizer strictly on training split only (prevents data leakage!)
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)

    classifier = LogisticRegression(
        C=2.5,
        max_iter=1500,
        class_weight="balanced",
        random_state=random_state,
    )
    classifier.fit(X_train_vec, y_train)
    y_pred = classifier.predict(X_test_vec).tolist()

    metrics = evaluate_predictions(y_test, y_pred, labels=labels, output_dir=ML_DIR)

    # 5-fold stratified CV on training set only using a Pipeline to avoid leakage
    from sklearn.pipeline import Pipeline
    cv_pipe = Pipeline([
        ("tfidf", TfidfVectorizer(lowercase=True, stop_words="english", ngram_range=(1, 2), sublinear_tf=True)),
        ("clf", LogisticRegression(C=2.5, max_iter=1500, class_weight="balanced", random_state=random_state)),
    ])
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=random_state)
    cv_scores = cross_val_score(cv_pipe, X_train, y_train, cv=cv, scoring="f1_macro")

    metrics["training_info"] = {
        "total_samples": len(df),
        "train_samples": len(X_train),
        "test_samples": len(X_test),
        "num_classes": len(labels),
        "classes": labels,
        "cv_5fold_f1_macro_mean": round(float(np.mean(cv_scores)), 4),
        "cv_5fold_f1_macro_std": round(float(np.std(cv_scores)), 4),
        "vocabulary_size": len(vectorizer.vocabulary_),
        "model_type": "TfidfVectorizer + LogisticRegression",
        "trained_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    }

    joblib.dump(classifier, CLASSIFIER_PATH)
    joblib.dump(vectorizer, VECTORIZER_PATH)
    METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    return metrics


if __name__ == "__main__":
    result = train()
    summary = {k: v for k, v in result.items() if k != "classification_report"}
    print(json.dumps(summary, indent=2))
