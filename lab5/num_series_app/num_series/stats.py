"""Базовые статистические показатели (реализованы вручную)."""

from __future__ import annotations

import math
from typing import Dict, Sequence


def _ensure_not_empty(data: Sequence[float]) -> None:
    """Проверяет, что входной ряд не пуст."""
    if not data:
        raise ValueError("Ряд пуст: расчёт статистики невозможен")


def mean(data: Sequence[float]) -> float:
    """Среднее арифметическое."""
    _ensure_not_empty(data)
    return sum(data) / len(data)


def median(data: Sequence[float]) -> float:
    """Медиана (устойчива к выбросам)."""
    _ensure_not_empty(data)
    s = sorted(data)
    k = len(s) // 2
    if len(s) % 2:
        return float(s[k])
    return (s[k - 1] + s[k]) / 2.0


def spread(data: Sequence[float]) -> float:
    """Размах ряда: max - min."""
    _ensure_not_empty(data)
    return float(max(data) - min(data))


def sample_stdev(data: Sequence[float]) -> float:
    """Выборочное стандартное отклонение (знаменатель n - 1)."""
    _ensure_not_empty(data)
    n = len(data)
    if n < 2:
        return 0.0
    m = mean(data)
    sq_diff_sum = sum((x - m) ** 2 for x in data)
    return math.sqrt(sq_diff_sum / (n - 1))


def skewness_pearson(data: Sequence[float]) -> float:
    """Вариант 9: коэффициент асимметрии по Пирсону: 3 * (mean - median) / stdev."""
    _ensure_not_empty(data)
    sd = sample_stdev(data)
    if sd == 0.0:
        return 0.0
    return 3.0 * (mean(data) - median(data)) / sd


def summarize(data: Sequence[float]) -> Dict[str, float]:
    """Сводный отчёт по ряду."""
    _ensure_not_empty(data)
    return {
        "count": len(data),
        "mean": mean(data),
        "median": median(data),
        "spread": spread(data),
        "skewness_pearson": skewness_pearson(data),
        "min": float(min(data)),
        "max": float(max(data)),
    }
