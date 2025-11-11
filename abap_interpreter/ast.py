from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Union


@dataclass
class Node:
    """Base class for all AST nodes."""


@dataclass
class Program(Node):
    statements: List[Node] = field(default_factory=list)


@dataclass
class Report(Node):
    name: str


@dataclass
class DataDeclaration(Node):
    name: str
    type_name: Optional[str] = None
    initial_value: Optional["Expression"] = None


@dataclass
class Assignment(Node):
    target: str
    value: "Expression"


@dataclass
class Move(Node):
    value: "Expression"
    target: str


@dataclass
class Add(Node):
    value: "Expression"
    target: str


@dataclass
class Subtract(Node):
    value: "Expression"
    target: str


@dataclass
class Write(Node):
    value: "Expression"


@dataclass
class If(Node):
    branches: List["IfBranch"]
    else_branch: Optional[List[Node]] = None


@dataclass
class IfBranch(Node):
    condition: "Expression"
    body: List[Node]


@dataclass
class While(Node):
    condition: "Expression"
    body: List[Node]


@dataclass
class Do(Node):
    iterations: Optional["Expression"]
    body: List[Node]


@dataclass
class Perform(Node):
    name: str


@dataclass
class Form(Node):
    name: str
    body: List[Node]


Expression = Union["BinaryOp", "UnaryOp", "Literal", "Identifier", "Comparison", "IsInitial"]


@dataclass
class BinaryOp(Node):
    left: "Expression"
    operator: str
    right: "Expression"


@dataclass
class UnaryOp(Node):
    operator: str
    operand: "Expression"


@dataclass
class Comparison(Node):
    left: "Expression"
    operator: str
    right: "Expression"


@dataclass
class IsInitial(Node):
    operand: "Expression"
    negate: bool = False


@dataclass
class Literal(Node):
    value: Union[int, str, bool]


@dataclass
class Identifier(Node):
    name: str
