from pydantic import BaseModel, field_validator


class MatrixInput(BaseModel):
    matrix: list[list[int]]

    @field_validator("matrix")
    @classmethod
    def validate_matrix(cls, value):
        if not value or not value[0]:
            raise ValueError("Матрица не должна быть пустой")

        width = len(value[0])

        if any(len(row) != width for row in value):
            raise ValueError("Строки должны иметь одинаковую длину")

        return value
