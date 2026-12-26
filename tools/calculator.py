
import ast
import operator
import math

from tools.base_tool import BaseTool


class CalculatorTool(BaseTool):

    OPERATORS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
        ast.UAdd: operator.pos,
        ast.USub: operator.neg
    }

    def __init__(self):
        super().__init__(
            name="calculator",
            description="Perform safe mathematical calculations."
        )

    def validate_number(self, value):

        if type(value) not in (int, float):
            raise ValueError("Only real numbers are supported.")

        if abs(value) > 10 ** 100:
            raise ValueError("Result exceeds the allowed limit.")

        if not math.isfinite(value):
            raise ValueError("Invalid numeric result.")

        return value

    def evaluate(self, node):

        if isinstance(node, ast.Constant):
            return self.validate_number(node.value)

        if isinstance(node, ast.BinOp):

            operator_type = type(node.op)

            if operator_type not in self.OPERATORS:
                raise ValueError("Unsupported operator.")

            left = self.evaluate(node.left)
            right = self.evaluate(node.right)

            if operator_type == ast.Pow and abs(right) > 100:
                raise ValueError("Exponent exceeds the allowed limit.")

            result = self.OPERATORS[operator_type](left, right)

            return self.validate_number(result)

        if isinstance(node, ast.UnaryOp):

            operator_type = type(node.op)

            if operator_type not in self.OPERATORS:
                raise ValueError("Unsupported unary operator.")

            value = self.evaluate(node.operand)

            return self.validate_number(
                self.OPERATORS[operator_type](value)
            )

        raise ValueError("Invalid mathematical expression.")

    def execute(self, expression=""):

        try:

            if not isinstance(expression, str):
                return self.failure("Expression must be text.")

            expression = expression.strip()

            if not expression:
                return self.failure("Expression cannot be empty.")

            if len(expression) > 200:
                return self.failure("Expression is too long.")

            expression = expression.replace("^", "**")

            tree = ast.parse(expression, mode="eval")

            if sum(1 for _ in ast.walk(tree)) > 100:
                return self.failure("Expression is too complex.")

            result = self.evaluate(tree.body)

            return self.success({
                "expression": expression,
                "answer": result
            })

        except ZeroDivisionError:
            return self.failure("Division by zero is not allowed.")

        except SyntaxError:
            return self.failure("Invalid mathematical syntax.")

        except Exception as error:
            return self.failure(error)
