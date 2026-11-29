"""Сохранение и чтение числовых рядов в формате JSON."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

PathLike = Union[str, Path]


def _validate_numeric_list(data: Any, context: str) -> List[float]:
    if not isinstance(data, list):
        raise ValueError(
            f"Поле 'data' в {context} должно быть списком, а не {type(data).__name__}"
        )
    if not data:
        raise ValueError(f"Ряд в {context} пуст")
    out: List[float] = []
    for i, v in enumerate(data):
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise ValueError(
                f"Элемент data[{i}] = {v!r} в {context} не является числом"
            )
        out.append(float(v))
    return out


def save_series_json(
    data: List[float],
    path: PathLike,
    meta: Optional[Dict[str, Any]] = None,
    indent: int = 2,
) -> None:
    """Сохраняет числовой ряд в JSON-файл."""
    if not data:
        raise ValueError("Ряд пуст: нечего сохранять")
    clean_data: List[float] = []
    for i, v in enumerate(data):
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise ValueError(f"Элемент data[{i}] = {v!r} не является числом")
        clean_data.append(float(v))

    payload: Dict[str, Any] = {
        "meta": {
            "n": len(clean_data),
            "created": datetime.now().isoformat(timespec="seconds"),
            **(meta or {}),
        },
        "data": clean_data,
    }
    file_path = Path(path)
    try:
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with file_path.open("w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=indent)
    except OSError as err:
        raise ValueError(f"Не удалось записать файл {file_path}: {err}") from err


def load_series_json(
    path: PathLike,
    with_meta: bool = False,
) -> Union[List[float], Tuple[List[float], Dict[str, Any]]]:
    """Читает числовой ряд из JSON-файла."""
    file_path = Path(path)
    if not file_path.exists():
        raise ValueError(f"Файл не найден: {file_path}")
    try:
        with file_path.open("r", encoding="utf-8") as f:
            payload = json.load(f)
    except json.JSONDecodeError as err:
        raise ValueError(
            f"Файл {file_path} не является корректным JSON: {err.msg} (строка {err.lineno})"
        ) from err
    except OSError as err:
        raise ValueError(f"Не удалось прочитать файл {file_path}: {err}") from err

    if isinstance(payload, list):
        raw_data, meta = payload, {}
    elif isinstance(payload, dict):
        if "data" not in payload:
            raise ValueError(f"В файле {file_path} нет поля 'data'")
        raw_data = payload["data"]
        meta = payload.get("meta", {}) or {}
    else:
        raise ValueError(
            f"Некорректная структура JSON в {file_path}: ожидался список или объект с 'data'"
        )

    result = _validate_numeric_list(raw_data, f"файле {file_path}")
    return (result, meta) if with_meta else result
