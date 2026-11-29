# Алгоритмическая обработка числовых рядов (`num_series_app`)

Модульное консольное приложение для генерации числовых рядов, расчёта базовых и дополнительных статистик (включая асимметрию по Пирсону для варианта 9), скользящего сглаживания (`SMA`, `WMA`, `EMA`, `CMA`, реализация на `deque`) и сохранения/загрузки данных.

## Примеры запуска

```bash
python main.py --kind power_square --n 3000 --window 10 --seed 42
python main.py --kind sine --n 20 --window 3 --seed 7 --save data/sine.json
python main.py --load data/sine.json --window 5
