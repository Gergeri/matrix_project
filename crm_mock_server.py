"""Локальный учебный эмулятор CRM."""
import sqlite3
from contextlib import closing
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI(title="Учебная CRM")
DB = Path(__file__).with_name("crm_mock.db")
API = "/rest/1/test/deals"


class Deal(BaseModel):
    operation_id: int
    source_matrix_id: int
    result_matrix_id: int
    min_row: int
    max_row: int
    created_at: str


def connect():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS deals (
        operation_id INTEGER PRIMARY KEY, source_matrix_id INTEGER,
        result_matrix_id INTEGER, min_row INTEGER, max_row INTEGER,
        created_at TEXT)""")
    return db


@app.get(API + "/{operation_id}")
def find(operation_id: int):
    with closing(connect()) as db:
        item = db.execute("SELECT * FROM deals WHERE operation_id = ?",
                          (operation_id,)).fetchone()
    if item is None:
        raise HTTPException(404, "Операция не найдена")
    return dict(item)


@app.post(API, status_code=201)
def create(deal: Deal):
    try:
        with closing(connect()) as db, db:
            db.execute("INSERT INTO deals VALUES (?, ?, ?, ?, ?, ?)",
                       (deal.operation_id, deal.source_matrix_id,
                        deal.result_matrix_id, deal.min_row, deal.max_row,
                        deal.created_at))
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Операция уже передана")
    return deal


@app.get("/", response_class=HTMLResponse)
def dashboard():
    from html import escape
    with closing(connect()) as db:
        query = "SELECT * FROM deals ORDER BY operation_id"
        rows = db.execute(query).fetchall()
    body = "".join(
        "<tr>" + "".join(f"<td>{escape(str(v))}</td>" for v in row) + "</tr>"
        for row in rows
    )
    return f"""<!doctype html><html lang="ru"><meta charset="utf-8">
    <title>Учебная CRM</title><style>
    body{{font:17px Segoe UI,sans-serif;margin:5%;color:#16304a}}
    table{{border-collapse:collapse;width:100%}}
    th,td{{padding:14px;text-align:left;border-bottom:1px solid #ccdbea}}
    th{{background:#16304a;color:white}}
    tr:nth-child(even){{background:#eff6fc}}
    </style><p>Учебная CRM · matrix_project</p>
    <h1>Перестановка строк матрицы</h1><p>Всего сделок: {len(rows)}</p>
    <table><tr><th>ID операции</th><th>ID исходной матрицы</th>
    <th>ID результата</th><th>Индекс строки min</th>
    <th>Индекс строки max</th><th>Дата операции</th></tr>{body}</table></html>
    """


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8080)
