from __future__ import annotations

from typing import List

from . import ast
from .runtime import ExecutionContext, RuntimeError_


class Interpreter:
    def __init__(self) -> None:
        self.context = ExecutionContext()

    def execute(self, program: ast.Program) -> List[str]:
        for statement in program.statements:
            self._execute_statement(statement)
        return self.context.output

    # ------------------------------------------------------------------
    # statement handlers
    # ------------------------------------------------------------------
    def _execute_statement(self, node: ast.Node) -> None:
        if isinstance(node, ast.Report):
            self.context.report_name = node.name
        elif isinstance(node, ast.DataDeclaration):
            self.context.ensure_variable(node)
        elif isinstance(node, ast.Assignment):
            value = self._evaluate_expression(node.value)
            self.context.set_variable(node.target, value)
        elif isinstance(node, ast.Move):
            value = self._evaluate_expression(node.value)
            self.context.set_variable(node.target, value)
        elif isinstance(node, ast.Add):
            value = self._evaluate_expression(node.value)
            self.context.update_variable(node.target, value, 'ADD')
        elif isinstance(node, ast.Subtract):
            value = self._evaluate_expression(node.value)
            self.context.update_variable(node.target, value, 'SUBTRACT')
        elif isinstance(node, ast.Write):
            value = self._evaluate_expression(node.value)
            self.context.output.append(self._format_value(value))
        elif isinstance(node, ast.If):
            self._execute_if(node)
        elif isinstance(node, ast.While):
            self._execute_while(node)
        elif isinstance(node, ast.Do):
            self._execute_do(node)
        elif isinstance(node, ast.Perform):
            self._execute_perform(node)
        elif isinstance(node, ast.Form):
            self.context.register_form(node)
        else:
            raise RuntimeError_(f'Unsupported statement type: {type(node).__name__}')

    def _execute_if(self, node: ast.If) -> None:
        for branch in node.branches:
            if self._truthy(self._evaluate_expression(branch.condition)):
                for statement in branch.body:
                    self._execute_statement(statement)
                return
        if node.else_branch:
            for statement in node.else_branch:
                self._execute_statement(statement)

    def _execute_while(self, node: ast.While) -> None:
        guard = 0
        while self._truthy(self._evaluate_expression(node.condition)):
            for statement in node.body:
                self._execute_statement(statement)
            guard += 1
            if guard > 10000:
                raise RuntimeError_('Loop iteration guard triggered (WHILE)')

    def _execute_do(self, node: ast.Do) -> None:
        if node.iterations is None:
            raise RuntimeError_('DO loop requires explicit iteration count in this interpreter')
        iterations_value = self._evaluate_expression(node.iterations)
        if not isinstance(iterations_value, int):
            raise RuntimeError_('DO iteration count must resolve to an integer')
        for _ in range(iterations_value):
            for statement in node.body:
                self._execute_statement(statement)

    def _execute_perform(self, node: ast.Perform) -> None:
        key = node.name.upper()
        if key not in self.context.forms:
            raise RuntimeError_(f'FORM {node.name} is not defined')
        form = self.context.forms[key]
        for statement in form.body:
            self._execute_statement(statement)

    # ------------------------------------------------------------------
    # expression handling
    # ------------------------------------------------------------------
    def _evaluate_expression(self, node: ast.Expression):
        if isinstance(node, ast.Literal):
            return node.value
        if isinstance(node, ast.Identifier):
            return self.context.get_variable(node.name).value
        if isinstance(node, ast.BinaryOp):
            left = self._evaluate_expression(node.left)
            right = self._evaluate_expression(node.right)
            if node.operator == '+':
                return left + right
            if node.operator == '-':
                return left - right
            if node.operator == '*':
                return left * right
            if node.operator == '/':
                return left / right
            if node.operator == 'AND':
                return self._truthy(left) and self._truthy(right)
            if node.operator == 'OR':
                return self._truthy(left) or self._truthy(right)
            raise RuntimeError_(f'Unsupported binary operator {node.operator}')
        if isinstance(node, ast.UnaryOp):
            value = self._evaluate_expression(node.operand)
            if node.operator == '-':
                return -value
            if node.operator == 'NOT':
                return not self._truthy(value)
            raise RuntimeError_(f'Unsupported unary operator {node.operator}')
        if isinstance(node, ast.Comparison):
            left = self._evaluate_expression(node.left)
            right = self._evaluate_expression(node.right)
            if node.operator == 'EQ':
                return left == right
            if node.operator == 'NEQ':
                return left != right
            if node.operator == 'LT':
                return left < right
            if node.operator == 'GT':
                return left > right
            if node.operator == 'LE':
                return left <= right
            if node.operator == 'GE':
                return left >= right
            raise RuntimeError_(f'Unsupported comparison operator {node.operator}')
        if isinstance(node, ast.IsInitial):
            value = self._evaluate_expression(node.operand)
            result = value in (None, '', 0, False)
            return not result if node.negate else result
        raise RuntimeError_(f'Unsupported expression type: {type(node).__name__}')

    def _format_value(self, value: object) -> str:
        if isinstance(value, bool):
            return 'TRUE' if value else 'FALSE'
        return str(value)

    @staticmethod
    def _truthy(value: object) -> bool:
        if isinstance(value, bool):
            return value
        if isinstance(value, (int, float)):
            return value != 0
        if isinstance(value, str):
            return value != ''
        return bool(value)
