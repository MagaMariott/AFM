# Классификация транзакций и граф контрагентов

Тестовое задание, **ветка A** (классификация по `categories.json`).

## Данные

Скопируйте выданные файлы в `data/`:

```bash
cp /path/to/transactions.csv /path/to/gold_set.csv /path/to/categories.json data/
```

## Запуск

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
jupyter nbconvert --execute notebooks/analysis.ipynb --to notebook --inplace
```

Либо откройте `notebooks/analysis.ipynb` в Jupyter и **Restart & Run All**.

Опционально — только пересборка БД для SQL:

```bash
PYTHONPATH=. python scripts/build_db.py
```

## Структура

- `src/` — валидация БИН/ИИН, очистка, классификаторы
- `sql/` — три запроса (пары, rolling-sum, концентрация входящих)
- `notebooks/analysis.ipynb` — EDA, очистка, SQL, Part 2
- `data/` — входные CSV/JSON (не в git)

## Краткие выводы

1. **80 800 → 80 000** строк после удаления 800 дубликатов по ключу операции.
2. Доля валидных БИН/ИИН (контрольная сумма РК): **~98.5% → ~99.5%** после нормализации O/I, пробелов, дефисов.
3. Период транзакций: **2024-01-01 — 2026-04-30**, **~5 783** уникальных контрагента.
4. Аномалии: отрицательные суммы (~380), пустые описания (~1%), смешанные форматы дат (все распарсились).
5. Keyword baseline на `gold_set`: **macro F1 ≈ 0.84**.
6. TF-IDF + LogReg, 5-fold CV на `gold_set`: **macro F1 ≈ 0.94**.
7. Чаще путаются **01.11 / 23.61** и **69.10 / 69.20** — нужны уточняющие ключевые слова и правила.
8. Порог ручной проверки для ML: **confidence < 0.25** (на gold CV).

## Часть 2

Два подхода: regex/keyword по `categories.json` и **TF-IDF (char n-grams) + LogisticRegression**. Метрики и confusion matrix — в ноутбуке, per-class report для обоих методов.
