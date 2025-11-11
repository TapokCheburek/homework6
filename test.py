import requests

from main import Calculator

BASE_URL = "http://localhost:8000"


def test_calculator():
    print("=== ТЕСТИРОВАНИЕ КАЛЬКУЛЯТОРА ===\n")

    print("1. Простое вычисление:")
    response = requests.post(f"{BASE_URL}/calculate", json={"a": 10, "b": 2, "op": "/"})
    print(f"   Результат: {response.json()}\n")

    print("2. Выражение: ")
    response = requests.post(f"{BASE_URL}/expression", json={"expression": "10 + 5"})
    print(f"   Результат: {response.json()}\n")
    # calculator = Calculator()
    # calculator.calculate_exp("(10+5)*2 + (8-3)/(4-2)")


if __name__ == "__main__":
    test_calculator()