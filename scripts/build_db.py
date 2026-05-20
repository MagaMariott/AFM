#!/usr/bin/env python3
"""Загрузка очищенных транзакций в SQLite (для SQL-запросов из ноутбука)."""

from pathlib import Path
import sqlite3
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.clean import clean_transactions  # noqa: E402

DATA = ROOT / "data"
DB_PATH = DATA / "transactions.db"


def main() -> None:
    raw = pd.read_csv(DATA / "transactions.csv", dtype=str)
    cleaned, _ = clean_transactions(raw)
    cleaned.to_csv(DATA / "cleaned_transactions.csv", index=False)

    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    cleaned.to_sql("transactions", conn, index=False, if_exists="replace")
    conn.close()
    print(f"OK: {len(cleaned)} rows -> {DB_PATH}")


if __name__ == "__main__":
    main()
