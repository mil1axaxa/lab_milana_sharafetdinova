"""Консольное меню диспетчерской."""
import argparse
from models import (make_shipment, add_reference, remove_reference,
                    DICTS, PRODUCTS, STATUSES, TRANSPORT)
from storage import Registry
from search import multi
from sorting import sort_ids, sort_by_keys
from report import table, summary


def seed(reg):
    demo = [
        ("2026-10-05", "АИ-92", 2400, "НПЗ Омск", "жд", "доставлено"),
        ("2026-11-02", "ДТ", 5100, "Станция Войновка", "жд", "в пути"),
        ("2026-11-18", "АИ-95", 1800, "НПЗ Омск", "авто", "погрузка"),
        ("2026-11-20", "мазут М-100", 7300, "Порт Приморск", "вода", "план"),
        ("2026-11-25", "СУГ", 900, "ГНС Челябинск", "авто", "план"),
    ]
    for date, product, volume, dest, transport, status in demo:
        reg.add(make_shipment(reg.next_id(), date, product, volume,
                              dest, transport, status))


def ask(prompt):
    return input(prompt).strip()


def cmd_add(reg):
    try:
        rec = make_shipment(
            reg.next_id(),
            ask("Дата (ГГГГ-ММ-ДД): "),
            ask(f"Продукт {sorted(PRODUCTS)}: "),
            float(ask("Объём, т: ") or 0),
            ask("Пункт назначения: "),
            ask(f"Транспорт {sorted(TRANSPORT)}: "),
            ask(f"Статус {sorted(STATUSES)}: "),
        )
    except (ValueError, KeyError) as exc:
        print(f"ошибка: {exc}")
        return
    reg.add(rec)
    print(f"добавлено id={rec['id']}")


def cmd_delete(reg):
    try:
        sid = int(ask("ID для удаления: "))
    except ValueError:
        print("ID - целое число")
        return
    print("удалено" if reg.delete(sid) else "такого ID нет")


def cmd_list_all(reg):
    ids = sort_ids(reg, reg.all_ids(), "date")
    print(table(reg, ids) if ids else "реестр пуст")
    print(f"записей: {len(ids)}")


def cmd_add_ref(reg):
    """Команда 7: пополнение справочника без перезапуска."""
    name = ask("Справочник (products/statuses/transports): ")
    if name not in DICTS:
        print("нет такого справочника")
        return
    value = ask("Значение: ")
    try:
        added = add_reference(name, value)
    except KeyError as exc:
        print(f"ошибка: {exc}")
        return
    print("добавлено" if added else "уже есть")


def cmd_remove_ref(reg):
    """Команда 8 (5.2 №1): удаление с проверкой ссылок."""
    name = ask("Справочник (products/statuses/transports): ")
    if name not in DICTS:
        print("нет такого справочника")
        return
    value = ask("Значение: ")
    if name == "products" and reg.by_product.get(value):
        print(f"нельзя: есть ссылки {sorted(reg.by_product[value])}")
        return
    if name == "statuses" and reg.by_status.get(value):
        print(f"нельзя: есть ссылки {sorted(reg.by_status[value])}")
        return
    if name == "transports":
        used = [sid for sid, r in reg.records.items() if r["transport"] == value]
        if used:
            print(f"нельзя: есть ссылки {used}")
            return
    try:
        removed = remove_reference(name, value)
    except KeyError as exc:
        print(f"ошибка: {exc}")
        return
    print("удалено" if removed else "такого значения нет")


def cmd_edit(reg):
    """Команда 9 (5.2 №2): редактирование с перестройкой индексов."""
    try:
        sid = int(ask("ID для редактирования: "))
    except ValueError:
        print("ID - целое число")
        return
    rec = reg.get(sid)
    if rec is None:
        print("такого ID нет")
        return
    print("Текущая запись:", rec)
    field = ask("Поле (date/product/volume/destination/transport/status): ")
    if field not in ("date", "product", "volume", "destination",
                     "transport", "status"):
        print("нельзя менять это поле")
        return
    raw = ask("Новое значение: ")
    data = dict(rec)
    data[field] = raw
    try:
        validated = make_shipment(
            data["id"], data["date"], data["product"], float(data["volume"]),
            data["destination"], data["transport"], data["status"])
    except (ValueError, KeyError) as exc:
        print(f"ошибка: {exc}")
        return
    reg.edit(sid, **{field: validated[field]})
    print("обновлено")


def cmd_search(reg):
    print("Пустой критерий = не учитывать.")
    product = ask("Продукт: ") or None
    dest = ask("Пункт назначения: ") or None
    status = ask("Статус: ") or None
    d_from = ask("Дата с: ") or None
    d_to = ask("Дата по: ") or None
    try:
        vol_lo = float(ask("Объём от (Enter = без ограничения): ") or 0) or None
        vol_hi = float(ask("Объём до (Enter = без ограничения): ") or 0) or None
    except ValueError:
        print("Объём должен быть числом")
        return
    ids = multi(reg, product=product, destination=dest, status=status,
                date_from=d_from, date_to=d_to,
                volume_lo=vol_lo, volume_hi=vol_hi)
    ids = sort_ids(reg, ids, "date")
    print(table(reg, ids) if ids else "ничего не найдено")
    print(f"записей: {len(ids)}")


def cmd_sort(reg):
    key = ask("Ключ (id/date/product/volume/destination/transport/status) [date]: ") or "date"
    second = ask("Второй ключ (Enter = нет): ") or None
    direction = ask("Направление (asc/desc) [asc]: ") or "asc"
    keys = [key] + ([second] if second else [])
    try:
        ids = sort_by_keys(reg, reg.all_ids(), *keys,
                           reverse=(direction == "desc"))
    except ValueError as exc:
        print(exc)
        return
    print(table(reg, ids) if ids else "реестр пуст")


def cmd_summary(reg):
    ids = reg.all_ids()
    if not ids:
        print("реестр пуст")
        return
    s = summary(reg, ids)
    print("Объём по продуктам, т:")
    for product, tons in sorted(s["volume_by_product"].items()):
        print(f"  {product:<22} {tons:.0f}".replace(",", " "))
    print("Объём по статусам, т:")
    for status, tons in sorted(s["volume_by_status"].items()):
        print(f"  {status:<12} {tons:.0f}".replace(",", " "))
    print(f"Уникальных пунктов назначения: {s['unique_destinations']} "
          f"(из {s['shipments']} записей)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true",
                    help="заполнить демо-набором при старте")
    ap.add_argument("--file", default="shipments.json")
    args = ap.parse_args()
    reg = Registry(args.file)
    if args.demo and not reg.records:     # идемпотентность seed
        seed(reg)

    menu = {
        "1": ("Добавить отгрузку", cmd_add),
        "2": ("Удалить по ID", cmd_delete),
        "3": ("Реестр (все, сортировка по дате)", cmd_list_all),
        "4": ("Поиск по критериям", cmd_search),
        "5": ("Сортировка", cmd_sort),
        "6": ("Сводка", cmd_summary),
        "7": ("Пополнить справочник", cmd_add_ref),
        "8": ("Удалить значение из справочника", cmd_remove_ref),
        "9": ("Редактировать запись", cmd_edit),
        "0": ("Выход", None),
    }
    while True:
        print()
        for k, (label, _) in menu.items():
            print(f"  {k}. {label}")
        choice = input("\\> ").strip()
        if choice == "0":
            break
        _, fn = menu.get(choice, (None, None))
        if fn is None:
            print("нет такой команды")
        else:
            fn(reg)


if __name__ == "__main__":
    main()