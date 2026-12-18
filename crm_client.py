"""Передача сохранённых операций из matrix.db в учебную CRM."""
import json
import logging
import sqlite3
from contextlib import closing
from pathlib import Path
from time import perf_counter

import httpx

ROOT = Path(__file__).resolve().parent
log = logging.getLogger("crm")


def read_operations():
    uri = (ROOT / "matrix.db").as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        db.row_factory = sqlite3.Row
        rows = db.execute("""
            SELECT id AS operation_id, source_matrix_id, result_matrix_id,
                   min_row, max_row, COALESCE(created_at, '') AS created_at
            FROM operations ORDER BY id
        """)
        return [dict(row) for row in rows]


def sync_one(client, data):
    key = data["operation_id"]
    try:
        response = client.get(f"deals/{key}")
        log.info("ID=%s GET %s", key, response.status_code)
        if response.status_code == 200:
            return "пропущена"
        if response.status_code != 404:
            return f"ошибка HTTP {response.status_code}"
        response = client.post("deals", json=data)
        log.info("ID=%s POST %s", key, response.status_code)
        if response.status_code == 201:
            return "создана"
        if response.status_code == 409:
            return "пропущена"
        return f"ошибка HTTP {response.status_code}"
    except httpx.RequestError as exc:
        log.error("ID=%s %s %s", key, exc.request.method, type(exc).__name__)
        return "ошибка соединения с CRM"


def main():
    logging.basicConfig(filename=ROOT / "crm_sync.log", encoding="utf-8",
                        level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s")
    try:
        config = (ROOT / "config.json").read_text(encoding="utf-8-sig")
        url = json.loads(config)["crm_url"]
        rows = read_operations()
        if not rows:
            print("В operations нет записей. Сохрани расчёт в проекте.")
            return 0
        with httpx.Client(base_url=url, timeout=5, trust_env=False) as client:
            start = perf_counter()
            count = 0
            for row in rows:
                status = sync_one(client, row)
                print(f"Операция №{row['operation_id']} — {status}")
                if status.startswith("ошибка"):
                    return 1
                count += status == "создана"
            elapsed = perf_counter() - start
            print(f"Создано: {count}. Пропущено: {len(rows)-count}. "
                  f"Время обмена: {elapsed:.4f} с.")
        return 0
    except (OSError, sqlite3.Error, ValueError, KeyError, httpx.InvalidURL,
            TypeError) as exc:
        log.error("Ошибка запуска: %s", type(exc).__name__)
        print("Проверь config.json и matrix.db:", type(exc).__name__)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
