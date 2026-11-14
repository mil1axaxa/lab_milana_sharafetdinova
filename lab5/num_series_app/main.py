from __future__ import annotations
import argparse
import sys
from typing import List

from num_series import (
    random_series,
    sine_series,
    trend_series,
    summarize,
    simple_moving_average,
    centered_moving_average,
    exponential_moving_average,
)

def build_series(kind: str, n: int, seed: int) -> List[float]:
    """Фабрика ряда."""
    if kind == "random":
        return random_series(n, low=-50, high=50, seed=seed)
    elif kind == "sine":
        return sine_series(n, amplitude=10.0, frequency=2, noise=1.5, seed=seed)
    elif kind == "trend":
        return trend_series(n, start=0.0, step=1.0, noise=0.5, seed=seed)
    else:
        raise ValueError(f"Неизвестный тип ряда: {kind!r}")

def print_series(title: str, values: List[float], fmt: str = "{:>10.3f}") -> None:
    """Печатает ряд в одну строку с выравниванием."""
    print(f"\n{title} (n = {len(values)}):")
    print(" + " + " ".join(fmt.format(v) for v in values))

def print_header(kind: str, n: int) -> None:
    print("=" * 60)
    print(f"Тип ряда: {kind}, n = {n}")
    print("=" * 60)

def main() -> int:
    parser = argparse.ArgumentParser(description="Точка входа: демонстрация модульного приложения обработки числовых рядов.")
    parser.add_argument("--kind", choices=["random", "sine", "trend"], default="sine", help="Тип ряда")
    parser.add_argument("-n", type=int, default=20, help="Количество точек")
    parser.add_argument("--window", type=int, default=3, help="Размер окна для скользящего среднего")
    parser.add_argument("--alpha", type=float, default=0.3, help="Коэффициент для EMA")
    parser.add_argument("--seed", type=int, default=42, help="Зерно ГПСЧ")

    args = parser.parse_args()

    try:
        data = build_series(args.kind, args.n, args.seed)
        print_header(args.kind, args.n)
        print_series("Исходный ряд", data)

        stats = summarize(data)
        print("\nСтатистика:")
        for k, v in stats.items():
            print(f"  {k}: {v:.3f}")

        sma = simple_moving_average(data, args.window)
        print_series(f"SMA (окно={args.window})", sma)

        cma = centered_moving_average(data, args.window)
        print_series(f"Центрированное MA (окно={args.window})", cma)

        ema = exponential_moving_average(data, args.alpha)
        print_series(f"EMA (alpha={args.alpha})", ema)
        print("=" * 60)

    except Exception as err:
        print(f"Ошибка: {err}", file=sys.stderr)
        return 1

    return 0

if __name__ == "__main__":
    sys.exit(main())
