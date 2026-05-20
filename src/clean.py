"""Очистка transactions.csv."""

from __future__ import annotations

from datetime import datetime

import pandas as pd

from .kz_ids import validate_and_fix

_DATE_FORMATS = (
    "%Y-%m-%d",
    "%Y/%m/%d",
    "%d/%m/%Y",
    "%d.%m.%Y",
    "%d-%m-%Y",
    "%m/%d/%Y",
)


def parse_date(raw) -> pd.Timestamp:
    if raw is None or (isinstance(raw, float) and raw != raw):
        return pd.NaT
    s = str(raw).strip()
    for fmt in _DATE_FORMATS:
        try:
            return pd.Timestamp(datetime.strptime(s, fmt))
        except ValueError:
            continue
    return pd.NaT


def clean_transactions(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Возвращает очищенный датафрейм и словарь метрик «было/стало»."""
    n0 = len(df)
    stats = {"rows_before": n0}

    out = df.copy()
    out["amount_kzt"] = pd.to_numeric(out["amount_kzt"], errors="coerce")

    for col in ("sender_id", "receiver_id"):
        fixed = out[col].map(lambda x: validate_and_fix(x))
        out[col] = fixed.map(lambda t: t[0])
        out[f"{col}_valid"] = fixed.map(lambda t: t[1])

    stats["valid_sender_share_before"] = None  # заполним после
    stats["valid_sender_share_after"] = out["sender_id_valid"].mean()
    stats["valid_receiver_share_after"] = out["receiver_id_valid"].mean()

    out["date_parsed"] = out["date"].map(parse_date)
    out["date_iso"] = out["date_parsed"].dt.strftime("%Y-%m-%d")

    # дубликаты: одна и та же операция после нормализации ключевых полей
    dup_cols = [
        "sender_id",
        "receiver_id",
        "date_iso",
        "amount_kzt",
        "description",
        "doc_type",
    ]
    dup_mask = out.duplicated(subset=dup_cols, keep="first")
    stats["duplicates_removed"] = int(dup_mask.sum())
    stats["dedup_rule"] = (
        "Удаляем повторы по (sender, receiver, date_iso, amount, description, doc_type) "
        "после нормализации ID и дат — полные копии строк в выгрузке."
    )
    out = out.loc[~dup_mask].reset_index(drop=True)

    stats["rows_after"] = len(out)
    stats["missing_description_pct"] = 100 * out["description"].isna().mean()
    stats["missing_amount_pct"] = 100 * out["amount_kzt"].isna().mean()

    return out, stats
