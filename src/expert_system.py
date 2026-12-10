import json
import math
from pathlib import Path

from src.processing_module import find_min_max
from src.database import SessionLocal
from src.crud import get_operations


RULES_PATH = Path(__file__).with_name("rules.json")


# Загрузка базы знаний
def load_rules():
    with open(RULES_PATH, encoding="utf-8") as file:
        return json.load(file)


# Определение логических фактов
def get_facts(matrix):
    facts = {
        rule["condition"]: False
        for rule in load_rules()
    }

    if not matrix:
        facts["empty_matrix"] = True
        return facts

    if any(not row or len(row) != len(matrix[0])
           for row in matrix):
        facts["invalid_shape"] = True
        return facts

    values = [value for row in matrix for value in row]

    if any(
        type(value) not in (int, float)
        or not math.isfinite(value)
        for value in values
    ):
        facts["invalid_values"] = True
        return facts

    min_row, max_row = find_min_max(matrix)

    facts["single_row"] = len(matrix) == 1
    facts["equal_elements"] = min(values) == max(values)
    facts["same_row"] = min_row == max_row
    facts["different_rows"] = min_row != max_row

    facts["repeated_extremes"] = (
        values.count(min(values)) > 1
        or values.count(max(values)) > 1
    )

    return facts


# Механизм логического вывода
def run_expert_system(matrix):
    facts = get_facts(matrix)
    recommendations = []
    applied_rules = []

    for rule in load_rules():
        if facts.get(rule["condition"], False):
            recommendation = rule["recommendation"]

            if recommendation not in recommendations:
                recommendations.append(recommendation)

            applied_rules.append(
                f'Правило {rule["id"]}: '
                f'{rule["explanation"]}'
            )

    return recommendations, applied_rules


# Вывод результатов и объяснений
def show_result(matrix):
    recommendations, applied_rules = run_expert_system(matrix)

    print("\nРекомендации экспертной системы:")

    for recommendation in recommendations:
        print("-", recommendation)

    print("\nОбъяснение решения:")

    for rule in applied_rules:
        print("-", rule)


# Ввод матрицы пользователем
def input_matrix():
    rows = int(input("Количество строк: "))
    matrix = []

    for i in range(rows):
        row = list(map(
            float,
            input(f"Строка {i + 1}: ").split()
        ))
        matrix.append(row)

    return matrix


# Анализ сохранённых матриц из базы данных
def analyze_database():
    with SessionLocal() as db:
        operations = get_operations(db)

        if not operations:
            print("В базе данных нет записей")
            return

        for operation in operations:
            print(f'\nОперация №{operation["id"]}')
            print("Исходная матрица:")

            for row in operation["source"]:
                print(row)

            show_result(operation["source"])

# Добавление нового правила
def add_rule():
    rules = load_rules()

    conditions = list(dict.fromkeys(
        rule["condition"] for rule in rules
    ))

    print("\nДоступные логические условия:")

    for i, condition in enumerate(conditions, 1):
        print(f"{i}. {condition}")

    try:
        index = int(input("Выберите условие: ")) - 1

        if not 0 <= index < len(conditions):
            print("Некорректный номер условия")
            return

    except ValueError:
        print("Ошибка ввода")
        return

    recommendation = input("Введите рекомендацию: ")
    explanation = input("Введите объяснение: ")

    new_rule = {
        "id": max(rule["id"] for rule in rules) + 1,
        "condition": conditions[index],
        "recommendation": recommendation,
        "explanation": explanation
    }

    rules.append(new_rule)

    with open(RULES_PATH, "w", encoding="utf-8") as file:
        json.dump(
            rules, file,
            ensure_ascii=False, indent=4
        )

    print("Новое правило успешно добавлено")


# Запуск программы
if __name__ == "__main__":
    while True:
        print("\nЭкспертная система обработки матриц")
        print("1. Ввести матрицу вручную")
        print("2. Анализ матриц из базы данных")
        print("3. Добавить новое правило")
        print("0. Выход")

        choice = input("Выберите действие: ")

        if choice == "1":
            try:
                show_result(input_matrix())
            except ValueError:
                print("Ошибка ввода данных")

        elif choice == "2":
            analyze_database()

        elif choice == "3":
            add_rule()

        elif choice == "0":
            break

        else:
            print("Неверный пункт меню")