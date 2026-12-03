from src.analytics import analyze_operations
from pathlib import Path
from fastapi.responses import FileResponse
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from src.database import get_db
from src.schemas import MatrixInput
from src import crud

app = FastAPI(
    title="Перестановка строк матрицы",
    description="API для обработки матриц и хранения результатов",
    version="1.2.0",
)


@app.get("/operations")
def get_operations(db: Session = Depends(get_db)):
    return crud.get_operations(db)


@app.get("/operations/{operation_id}")
def get_operation(operation_id: int, db: Session = Depends(get_db)):
    result = crud.get_operation(db, operation_id)

    if result is None:
        raise HTTPException(404, "Операция не найдена")

    return result


@app.post("/operations", status_code=201)
def create_operation(data: MatrixInput, db: Session = Depends(get_db)):
    return crud.create_operation(db, data.matrix)


@app.put("/operations/{operation_id}")
def update_operation(
    operation_id: int,
    data: MatrixInput,
    db: Session = Depends(get_db),
):
    result = crud.update_operation(db, operation_id, data.matrix)

    if result is None:
        raise HTTPException(404, "Операция не найдена")

    return result


@app.delete("/operations/{operation_id}")
def delete_operation(operation_id: int, db: Session = Depends(get_db)):
    if not crud.delete_operation(db, operation_id):
        raise HTTPException(404, "Операция не найдена")

    return {"message": "Операция удалена"}


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(
        Path(__file__).parent / "templates" / "index.html"
    )


@app.get("/statistics")
def statistics(db: Session = Depends(get_db)):
    return analyze_operations(db)
