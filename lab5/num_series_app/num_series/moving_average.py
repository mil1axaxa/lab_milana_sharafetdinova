from typing import Sequence, List

def check_window(window: int, n: int) -> None:
    """Проверка корректности размера окна."""
    if window < 1:
        raise ValueError(f"Размер окна должен быть >= 1 (получено: {window})")
    if window > n:
        raise ValueError(f"Размер окна ({window}) больше длины ряда ({n})")

def simple_moving_average(data: Sequence[float], window: int) -> List[float]:
    """Простое скользящее среднее (SMA) через бегущую сумму O(n)."""
    n = len(data)
    check_window(window, n)
    
    running = sum(data[:window])
    result = [running / window]
    
    for i in range(window, n):
        running += data[i] - data[i - window]
        result.append(running / window)
    return result

def centered_moving_average(data: Sequence[float], window: int) -> List[float]:
    """Центрированное скользящее среднее (требует нечётное окно)."""
    if window % 2 == 0:
        raise ValueError("Для центрированного MA размер окна должен быть нечётным")
    sma = simple_moving_average(data, window)
    half = window // 2
    # Возвращаем сглаженный массив, выровненный по центру
    return sma[half:-half] if half < len(sma) else sma

def exponential_moving_average(data: Sequence[float], alpha: float = 0.3) -> List[float]:
    """Экспоненциальное скользящее среднее (EMA)."""
    if not (0 < alpha <= 1):
        raise ValueError(f"Alpha должна быть в диапазоне (0, 1], получено: {alpha}")
    if not data:
        return []
    
    ema = [data[0]]
    for i in range(1, len(data)):
        val = alpha * data[i] + (1 - alpha) * ema[-1]
        ema.append(val)
    return ema