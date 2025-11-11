from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from . import ast


class RuntimeError_(Exception):
    """Custom runtime error for interpreter issues."""


@dataclass
class Variable:
    name: str
    type_name: Optional[str]
    value: object = None


@dataclass
class ExecutionContext:
    variables: Dict[str, Variable] = field(default_factory=dict)
    forms: Dict[str, ast.Form] = field(default_factory=dict)
    output: List[str] = field(default_factory=list)
    report_name: Optional[str] = None

    def get_variable(self, name: str) -> Variable:
        key = name.upper()
        if key not in self.variables:
            raise RuntimeError_(f'Variable {name} is not defined')
        return self.variables[key]

    def ensure_variable(self, declaration: ast.DataDeclaration) -> None:
        key = declaration.name.upper()
        if key in self.variables:
            return
        default_value = self._default_value_for_type(declaration.type_name)
        value = self._evaluate_literal(declaration.initial_value) if declaration.initial_value else default_value
        self.variables[key] = Variable(name=declaration.name, type_name=declaration.type_name, value=value)

    def set_variable(self, name: str, value: object) -> None:
        key = name.upper()
        if key not in self.variables:
            self.variables[key] = Variable(name=name, type_name=None, value=value)
        else:
            var = self.variables[key]
            var.value = self._coerce(value, var.type_name)

    def update_variable(self, name: str, delta: object, op: str) -> None:
        var = self.get_variable(name)
        current = self._coerce(var.value, var.type_name)
        operand = self._coerce(delta, var.type_name)
        if not isinstance(current, (int, float)):
            raise RuntimeError_(f'Variable {name} does not hold a numeric value')
        if not isinstance(operand, (int, float)):
            raise RuntimeError_(f'Operand for {op} must be numeric')
        if op == 'ADD':
            result = current + operand
        elif op == 'SUBTRACT':
            result = current - operand
        else:
            raise RuntimeError_(f'Unsupported update operation {op}')
        var.value = self._coerce(result, var.type_name)

    def register_form(self, form: ast.Form) -> None:
        key = form.name.upper()
        self.forms[key] = form

    def _default_value_for_type(self, type_name: Optional[str]) -> object:
        if type_name is None:
            return 0
        type_name = type_name.upper()
        if type_name == 'I':
            return 0
        if type_name == 'STRING':
            return ''
        return None

    def _coerce(self, value: object, type_name: Optional[str]) -> object:
        if type_name is None:
            return value
        type_name = type_name.upper()
        if type_name == 'I':
            if isinstance(value, bool):
                return int(value)
            if isinstance(value, (int, float)):
                return int(value)
            if isinstance(value, str) and value.strip():
                return int(value)
            if isinstance(value, str):
                return 0
            raise RuntimeError_(f'Cannot coerce {value!r} to type I')
        if type_name == 'STRING':
            return str(value)
        return value

    def _evaluate_literal(self, expr: Optional[ast.Expression]) -> object:
        if expr is None:
            return None
        if isinstance(expr, ast.Literal):
            return expr.value
        raise RuntimeError_('Initial value must be a literal expression')
