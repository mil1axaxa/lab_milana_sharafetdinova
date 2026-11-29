"""Алгоритмы скользящих средних и бенчмарк list vs deque."""

from __future__ import annotations

import time
from collections import deque
from typing import Dict, List, Sequence


def check_window(window: int, n: int) -> None:
    """Проверяет корректность размера окна window для ряда длины n."""
    if isinstance(window, bool) or not isinstance(window, int):
        raise ValueError(f"window должен быть целым числом, получено: {window!r}")
    if window < 1:
        raise ValueError(f"window должен быть >= 1, получено: {window}")
    if window > n:
        raise ValueError(
            f"window ({window}) больше длины ряда ({n}): расчёт невозможен"
        )


def _check_alpha(alpha: float) -> None:
    """Проверяет коэффициент сглаживания alpha в интервале (0, 1]."""
    if isinstance(alpha, bool) or not isinstance(alpha, (int, float)):
        raise ValueError(f"alpha должен быть числом в (0, 1], получено: {alpha!r}")
    if not (0.0 < float(alpha) <= 1.0):
        raise ValueError(f"alpha должен быть в (0, 1], получено: {alpha}")


def simple_moving_average(data: Sequence[float], window: int) -> List[float]:
    """Простая скользящая средняя (SMA) за O(n) через бегущую сумму."""
    if not data:
        raise ValueError("Ряд пуст: расчёт SMA невозможен")
    check_window(window, len(data))
    running = sum(data[:window])
    result: List[float] = [running / window]
    for i in range(window, len(data)):
        running += data[i] - data[i - window]
        result.append(running / window)
    return result


def centered_moving_average(data: Sequence[float], window: int) -> List[float]:
    """Центрированное скользящее среднее для нечётного окна."""
    if not data:
        raise ValueError("Ряд пуст: расчёт CMA невозможен")
    check_window(window, len(data))
    if window % 2 == 0:
        raise ValueError(
            f"Центрированное МА требует нечётного window, получено: {window}"
        )
    return simple_moving_average(data, window)


def exponential_moving_average(data: Sequence[float], alpha: float) -> List[float]:
    """Экспоненциальное скользящее среднее (EMA)."""
    if not data:
        raise ValueError("Ряд пуст: расчёт EMA невозможен")
    _check_alpha(alpha)
    a = float(alpha)
    prev = float(data[0])
    result: List[float] = [prev]
    for x in data[1:]:
        prev = a * float(x) + (1.0 - a) * prev
        result.append(prev)
    return result


def weighted_moving_average(data: Sequence[float], window: int) -> List[float]:
    """Вариант 9: взвешенное скользящее среднее (WMA) с линейными весами 1..window."""
    if not data:
        raise ValueError("Ряд пуст: расчёт WMA невозможен")
    check_window(window, len(data))
    denom = window * (window + 1) / 2.0
    result: List[float] = []
    for i in range(len(data) - window + 1):
        chunk = data[i : i + window]
        weighted_sum = sum((idx + 1) * val for idx, val in enumerate(chunk))
        result.append(weighted_sum / denom)
    return result


def simple_moving_average_deque(data: Sequence[float], window: int) -> List[float]:
    """SMA с использованием collections.deque."""
    if not data:
        raise ValueError("Ряд пуст: расчёт SMA невозможен")
    check_window(window, len(data))
    result: List[float] = []
    d: deque[float] = deque()
    running_sum = 0.0
    for x in data:
        d.append(float(x))
        running_sum += float(x)
        if len(d) > window:
            running_sum -= d.popleft()
        if len(d) == window:
            result.append(running_sum / window)
    return result


def benchmark_moving_average(
    data: Sequence[float],
    window: int,
    repeats: int = 1000,
) -> Dict[str, float]:
    """Замеряет среднее время выполнения SMA для list и deque."""
    if not data:
        raise ValueError("Ряд пуст: бенчмарк невозможен")
    check_window(window, len(data))
    if isinstance(repeats, bool) or not isinstance(repeats, int) or repeats < 1:
        raise ValueError(f"repeats должен быть положительным целым, получено: {repeats!r}")

    t0 = time.perf_counter()
    for _ in range(repeats):
        simple_moving_average(data, window)
    t_list = (time.perf_counter() - t0) / repeats

    t0 = time.perf_counter()
    for _ in range(repeats):
        simple_moving_average_deque(data, window)
    t_deque = (time.perf_counter() - t0) / repeats

    return {"list": t_list, "deque": t_deque}
