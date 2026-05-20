"""Проверка БИН/ИИН РК: 12 цифр + контрольный разряд (mod 11, два набора весов)."""

from __future__ import annotations

import re
from typing import Optional

_WEIGHTS_1 = tuple(range(1, 12))
_WEIGHTS_2 = (3, 4, 5, 6, 7, 8, 9, 10, 11, 1, 2)


def _control_digit(digits11: str) -> Optional[int]:
    total = sum(int(d) * w for d, w in zip(digits11, _WEIGHTS_1)) % 11
    if total == 10:
        total = sum(int(d) * w for d, w in zip(digits11, _WEIGHTS_2)) % 11
    return None if total == 10 else total


def normalize_id(raw) -> Optional[str]:
    """Типичные опечатки в CSV: O/0, I/1, пробелы, дефисы."""
    if raw is None or (isinstance(raw, float) and raw != raw):
        return None
    s = str(raw).strip().upper()
    s = re.sub(r"[\s\-–—]", "", s)
    s = s.replace("O", "0").replace("I", "1").replace("L", "1")
    return s if s else None


def is_valid_bin_iin(value: str) -> bool:
    if not value or len(value) != 12 or not value.isdigit():
        return False
    month, day = int(value[2:4]), int(value[4:6])
    if not (1 <= month <= 12 and 1 <= day <= 31):
        return False
    expected = _control_digit(value[:11])
    return expected is not None and expected == int(value[11])


def validate_and_fix(raw) -> tuple[Optional[str], bool]:
    """Возвращает (нормализованный id, прошёл ли контрольную сумму)."""
    norm = normalize_id(raw)
    if norm is None:
        return None, False
    return norm, is_valid_bin_iin(norm)
