from src.database import SessionLocal
from src.models import Matrix, MatrixElement, Operation
from src.processing_module import find_min_max, swap_rows


def save_matrix(db, data):
    matrix = Matrix()
    db.add(matrix)
    db.flush()

    for i, row in enumerate(data):
        for j, value in enumerate(row):
            db.add(MatrixElement(
                matrix_id=matrix.id,
                row_index=i,
                col_index=j,
                value=value,
            ))

    return matrix


def seed():
    with SessionLocal() as db:
        source = [
            [5, 2, 8],
            [1, 4, 6],
            [9, 3, 7],
        ]

        original = save_matrix(db, source)

        result = [row.copy() for row in source]
        min_row, max_row = find_min_max(result)
        swap_rows(result, max_row, min_row)

        processed = save_matrix(db, result)

        db.add(Operation(
            source_matrix_id=original.id,
            result_matrix_id=processed.id,
            min_row=min_row,
            max_row=max_row,
        ))

        db.commit()

        print("Тестовые данные успешно добавлены.")
        print("Исходная матрица:", source)
        print("Результат:", result)


if __name__ == "__main__":
    seed()
