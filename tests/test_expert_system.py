import unittest

from src.expert_system import run_expert_system


class TestExpertSystem(unittest.TestCase):

    def test_different_rows(self):
        result, rules = run_expert_system(
            [[1, 2], [3, 4]]
        )
        self.assertIn(
            "Необходимо переставить строки", result
        )
        self.assertTrue(
            any(r.startswith("Правило 7:") for r in rules)
        )

    def test_same_row(self):
        result, rules = run_expert_system(
            [[1, 9], [4, 5]]
        )
        self.assertIn(
            "Перестановка не требуется", result
        )

    def test_equal_elements(self):
        result, rules = run_expert_system(
            [[5, 5], [5, 5]]
        )
        self.assertIn(
            "Перестановка не требуется", result
        )
        self.assertIn(
            "Использовать первые найденные элементы", result
        )

    def test_invalid_matrix(self):
        result, rules = run_expert_system(
            [[1, 2, 3], [4, 5]]
        )
        self.assertIn(
            "Некорректная матрица", result
        )

    def test_invalid_data(self):
        for matrix in ([], [["a", 2]], [[float("nan")]]):
            with self.subTest(matrix=matrix):
                result, rules = run_expert_system(matrix)
                self.assertIn(
                    "Обработка невозможна", result
                )


if __name__ == "__main__":
    unittest.main()