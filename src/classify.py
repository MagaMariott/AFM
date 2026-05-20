"""Классификация description по categories.json."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.pipeline import Pipeline


def load_categories(path: Path) -> dict[str, dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _compile_keyword_patterns(categories: dict) -> list[tuple[str, re.Pattern]]:
    patterns = []
    for code, meta in categories.items():
        kws = meta.get("keywords", [])
        if not kws:
            continue
        # длинные ключи первыми — меньше ложных срабатываний на коротких
        kws_sorted = sorted(kws, key=len, reverse=True)
        body = "|".join(re.escape(k) for k in kws_sorted)
        patterns.append((code, re.compile(body, re.IGNORECASE)))
    return patterns


def keyword_predict(text: str, patterns: list[tuple[str, re.Pattern]]) -> tuple[str | None, float]:
    if not isinstance(text, str) or not text.strip():
        return None, 0.0
    hits = []
    for code, pat in patterns:
        if pat.search(text):
            hits.append(code)
    if not hits:
        return None, 0.0
    if len(hits) == 1:
        return hits[0], 0.85
    # несколько категорий — низкая уверенность
    return hits[0], 0.45


def keyword_baseline(
    texts: pd.Series, categories: dict
) -> pd.DataFrame:
    patterns = _compile_keyword_patterns(categories)
    rows = []
    for t in texts.fillna(""):
        code, conf = keyword_predict(str(t), patterns)
        rows.append({"pred_code": code, "confidence": conf})
    return pd.DataFrame(rows)


def train_tfidf_logreg(
    train_texts: pd.Series, train_labels: pd.Series
) -> Pipeline:
    pipe = Pipeline(
        [
            (
                "tfidf",
                TfidfVectorizer(
                    analyzer="char_wb",
                    ngram_range=(3, 5),
                    min_df=1,
                    max_features=25000,
                ),
            ),
            (
                "clf",
                LogisticRegression(
                    max_iter=2000,
                    class_weight="balanced",
                    random_state=42,
                ),
            ),
        ]
    )
    pipe.fit(train_texts.fillna(""), train_labels)
    return pipe


def ml_predict(pipe: Pipeline, texts: pd.Series) -> pd.DataFrame:
    proba = pipe.predict_proba(texts.fillna(""))
    codes = pipe.classes_
    idx = proba.argmax(axis=1)
    return pd.DataFrame(
        {
            "pred_code": codes[idx],
            "confidence": proba.max(axis=1),
        }
    )


def evaluate(y_true: pd.Series, y_pred: pd.Series, labels: list[str]) -> dict[str, Any]:
    y_t = y_true.astype(str)
    y_p = y_pred.astype(str).replace("nan", "NONE")
    report = classification_report(
        y_t, y_p, labels=labels, output_dict=True, zero_division=0
    )
    cm = confusion_matrix(y_t, y_p, labels=labels)
    return {"report": report, "confusion_matrix": cm, "labels": labels}
