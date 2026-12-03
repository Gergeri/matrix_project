import numpy as np

from src.crud import get_operations


def analyze_operations(db):
    operations = get_operations(db)

    values = [
        value
        for operation in operations
        for row in operation["source"]
        for value in row
    ]

    if not values:
        return {
            "operations": 0,
            "elements": 0,
            "minimum": None,
            "maximum": None,
            "mean": None,
            "median": None,
            "std": None,
        }

    data = np.array(values)

    return {
        "operations": len(operations),
        "elements": len(values),
        "minimum": float(np.min(data)),
        "maximum": float(np.max(data)),
        "mean": round(float(np.mean(data)), 2),
        "median": float(np.median(data)),
        "std": round(float(np.std(data)), 2),
    }
