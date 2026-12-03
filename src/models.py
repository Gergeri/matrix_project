from sqlalchemy import (
    Column, Integer, Float, DateTime, ForeignKey,
    UniqueConstraint, CheckConstraint, func
)
from sqlalchemy.orm import relationship

from src.database import Base


class Matrix(Base):
    __tablename__ = "matrices"

    id = Column(Integer, primary_key=True)
    created_at = Column(DateTime, server_default=func.now())

    elements = relationship(
        "MatrixElement",
        back_populates="matrix",
        cascade="all, delete-orphan",
    )


class MatrixElement(Base):
    __tablename__ = "matrix_elements"

    id = Column(Integer, primary_key=True)
    matrix_id = Column(
        Integer, ForeignKey("matrices.id"), nullable=False
    )
    row_index = Column(Integer, nullable=False)
    col_index = Column(Integer, nullable=False)
    value = Column(Float, nullable=False)

    matrix = relationship("Matrix", back_populates="elements")

    __table_args__ = (
        UniqueConstraint("matrix_id", "row_index", "col_index"),
        CheckConstraint("row_index >= 0"),
        CheckConstraint("col_index >= 0"),
    )


class Operation(Base):
    __tablename__ = "operations"

    id = Column(Integer, primary_key=True)
    source_matrix_id = Column(
        Integer, ForeignKey("matrices.id"), nullable=False
    )
    result_matrix_id = Column(
        Integer, ForeignKey("matrices.id"), nullable=False
    )
    min_row = Column(Integer, nullable=False)
    max_row = Column(Integer, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

    source_matrix = relationship(
        "Matrix", foreign_keys=[source_matrix_id]
    )
    result_matrix = relationship(
        "Matrix", foreign_keys=[result_matrix_id]
    )
