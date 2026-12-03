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


def read_matrix(matrix):
    rows = {}

    for element in sorted(
        matrix.elements,
        key=lambda e: (e.row_index, e.col_index),
    ):
        rows.setdefault(element.row_index, []).append(element.value)

    return list(rows.values())


def operation_to_dict(operation):
    return {
        "id": operation.id,
        "source": read_matrix(operation.source_matrix),
        "result": read_matrix(operation.result_matrix),
        "min_row": operation.min_row,
        "max_row": operation.max_row,
        "created_at": operation.created_at,
    }


def create_operation(db, data):
    source = save_matrix(db, data)

    result = [row.copy() for row in data]
    min_row, max_row = find_min_max(result)
    swap_rows(result, max_row, min_row)

    processed = save_matrix(db, result)

    operation = Operation(
        source_matrix_id=source.id,
        result_matrix_id=processed.id,
        min_row=min_row,
        max_row=max_row,
    )

    db.add(operation)
    db.commit()
    db.refresh(operation)

    return operation_to_dict(operation)


def get_operations(db):
    operations = db.query(Operation).all()
    return [operation_to_dict(op) for op in operations]


def get_operation(db, operation_id):
    operation = db.get(Operation, operation_id)

    if operation is None:
        return None

    return operation_to_dict(operation)


def update_operation(db, operation_id, data):
    operation = db.get(Operation, operation_id)

    if operation is None:
        return None

    old_source = operation.source_matrix
    old_result = operation.result_matrix

    source = save_matrix(db, data)

    result = [row.copy() for row in data]
    min_row, max_row = find_min_max(result)
    swap_rows(result, max_row, min_row)

    processed = save_matrix(db, result)

    operation.source_matrix = source
    operation.result_matrix = processed
    operation.min_row = min_row
    operation.max_row = max_row

    db.flush()
    db.delete(old_source)
    db.delete(old_result)
    db.commit()
    db.refresh(operation)

    return operation_to_dict(operation)


def delete_operation(db, operation_id):
    operation = db.get(Operation, operation_id)

    if operation is None:
        return False

    source = operation.source_matrix
    result = operation.result_matrix

    db.delete(operation)
    db.flush()
    db.delete(source)
    db.delete(result)
    db.commit()

    return True
