from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import re

app = FastAPI(title="Простой калькулятор")

class OperationRequest(BaseModel):
    a: float
    b: float
    op: str

class ExpressionRequest(BaseModel):
    expression: str

class Calculator:
    def __init__(self):
        self.current_expr = ""
        self.operations = {
            '+': lambda x, y: x + y,
            '-': lambda x, y: x - y,
            '*': lambda x, y: x * y,
            '/': lambda x, y: x / y if y != 0 else None
        }

    def simple_calc(self, a: float, b: float, op: str) -> float:
        if op not in self.operations:
            raise ValueError(f"Неподдерживаемая операция: {op}")

        result = self.operations[op](a, b)
        if result is None:
            raise ValueError("Деление на ноль")

        return result

    @staticmethod
    def infix_to_postfix(expression):
        precedence = {'+': 1, '-': 1, '*': 2, '/': 2, '^': 3}
        operator_stack = []
        postfix_list = []
        tokens = expression.replace(" ", "")  # Удаляем пробелы

        for token in tokens:
            if token.isalnum():  # Операнд
                postfix_list.append(token)
            elif token == '(':
                operator_stack.append(token)
            elif token == ')':
                while operator_stack and operator_stack[-1] != '(':
                    postfix_list.append(operator_stack.pop())
                operator_stack.pop()  # Удаляем '('
            else:  #
                while (operator_stack and
                       operator_stack[-1] != '(' and
                       precedence.get(token, 0) <= precedence.get(operator_stack[-1], 0)):
                    postfix_list.append(operator_stack.pop())
                operator_stack.append(token)

        while operator_stack:
            postfix_list.append(operator_stack.pop())

        return " ".join(postfix_list)

    def calculate_postfix(self, expression: str):
        stack = []
        for token in expression.split():
            if token.isdigit():
                stack.append(float(token))
            else:
                operand2 = stack.pop()
                operand1 = stack.pop()
                result = self.operations[token](operand1, operand2)

                stack.append(result)
        print(stack[0])
        return stack[0]

    def calculate_exp(self, expression: str) -> float:
        # Преобразуем в постфиксную запись
        postfix = self.infix_to_postfix(expression)
        print(f"Постфиксная запись: {postfix}")

        # Вычисляем
        return self.calculate_postfix(postfix)

calculator = Calculator()

@app.post("/calculate")
async def calculate_simple(request: OperationRequest):
    """Простая операция с двумя числами"""
    try:
        result = calculator.simple_calc(request.a, request.b, request.op)
        calculator.current_expr = f"({request.a} {request.op} {request.b})"
        return {"expression": calculator.current_expr, "result": result}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/expression")
async def calculate_expression(request: ExpressionRequest):
    try:
        print(request.expression)
        result = calculator.calculate_exp(request.expression)
        print(result)
        calculator.current_expr = request.expression
        return {"expression": request.expression, "result": "result"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.on_event("startup")
async def startup_event():
    print("Доступные эндпоинты:")
    for route in app.routes:
        print(f"{route.methods} - {route.path}")