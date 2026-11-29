"""Пакет алгоритмической обработки числовых рядов."""

from .deque_average import (
    centered_moving_average_deque,
    exponential_moving_average_deque,
    simple_moving_average_deque,
)
from .generator import (
    power_square_series,
    random_series,
    sine_series,
    trend_series,
)
from .io_file import load_series_auto, load_series_csv, load_series_txt
from .io_json import load_series_json, save_series_json
from .moving_average import (
    benchmark_moving_average,
    centered_moving_average,
    exponential_moving_average,
    simple_moving_average,
    weighted_moving_average,
)
from .stats import mean, median, sample_stdev, skewness_pearson, spread, summarize

__all__ = [
    "random_series",
    "sine_series",
    "trend_series",
    "power_square_series",
    "mean",
    "median",
    "spread",
    "sample_stdev",
    "skewness_pearson",
    "summarize",
    "simple_moving_average",
    "centered_moving_average",
    "exponential_moving_average",
    "weighted_moving_average",
    "benchmark_moving_average",
    "simple_moving_average_deque",
    "centered_moving_average_deque",
    "exponential_moving_average_deque",
    "save_series_json",
    "load_series_json",
    "load_series_txt",
    "load_series_csv",
    "load_series_auto",
]

__version__ = "1.2.0"
