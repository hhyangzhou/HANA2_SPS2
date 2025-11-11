from __future__ import annotations

from typing import List, Optional

from . import ast
from .tokenizer import Token, tokenize


class ParseError(Exception):
    pass


class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.position = 0

    @classmethod
    def parse(cls, text: str) -> ast.Program:
        tokens = tokenize(text)
        parser = cls(tokens)
        return parser.parse_program()

    # ------------------------------------------------------------------
    # helper utilities
    # ------------------------------------------------------------------
    def current(self) -> Token:
        return self.tokens[self.position]

    def match(self, *types: str) -> Optional[Token]:
        if self.current().type in types:
            token = self.current()
            self.position += 1
            return token
        return None

    def expect(self, *types: str) -> Token:
        token = self.match(*types)
        if token is None:
            expected = ', '.join(types)
            actual = self.current().type
            raise ParseError(f'Expected one of {expected}, got {actual}')
        return token

    def parse_program(self) -> ast.Program:
        statements: List[ast.Node] = []
        while self.current().type != 'EOF':
            statements.append(self.parse_statement())
        return ast.Program(statements)

    def parse_statement(self) -> ast.Node:
        token_type = self.current().type
        if token_type == 'REPORT':
            return self.parse_report()
        if token_type == 'DATA':
            return self.parse_data()
        if token_type == 'IDENTIFIER':
            return self.parse_assignment()
        if token_type == 'MOVE':
            return self.parse_move()
        if token_type == 'ADD':
            return self.parse_add()
        if token_type == 'SUBTRACT':
            return self.parse_subtract()
        if token_type == 'WRITE':
            return self.parse_write()
        if token_type == 'IF':
            return self.parse_if()
        if token_type == 'WHILE':
            return self.parse_while()
        if token_type == 'DO':
            return self.parse_do()
        if token_type == 'PERFORM':
            return self.parse_perform()
        if token_type == 'FORM':
            return self.parse_form()
        raise ParseError(f'Unexpected token {token_type} at position {self.current().position}')

    def parse_report(self) -> ast.Report:
        self.expect('REPORT')
        name = self.expect('IDENTIFIER').text
        self.match('PERIOD')
        return ast.Report(name)

    def parse_data(self) -> ast.DataDeclaration:
        self.expect('DATA')
        name = self.expect('IDENTIFIER').text
        type_name: Optional[str] = None
        initial_value: Optional[ast.Expression] = None
        if self.match('TYPE'):
            type_name = self.expect('IDENTIFIER').text.upper()
        if self.match('VALUE'):
            self.match('EQ')
            initial_value = self.parse_expression()
        self.match('PERIOD')
        return ast.DataDeclaration(name=name, type_name=type_name, initial_value=initial_value)

    def parse_assignment(self) -> ast.Assignment:
        target = self.expect('IDENTIFIER').text
        self.expect('EQ')
        value = self.parse_expression()
        self.match('PERIOD')
        return ast.Assignment(target=target, value=value)

    def parse_move(self) -> ast.Move:
        self.expect('MOVE')
        value = self.parse_expression()
        self.expect('TO')
        target = self.expect('IDENTIFIER').text
        self.match('PERIOD')
        return ast.Move(value=value, target=target)

    def parse_add(self) -> ast.Add:
        self.expect('ADD')
        value = self.parse_expression()
        self.expect('TO')
        target = self.expect('IDENTIFIER').text
        self.match('PERIOD')
        return ast.Add(value=value, target=target)

    def parse_subtract(self) -> ast.Subtract:
        self.expect('SUBTRACT')
        value = self.parse_expression()
        self.expect('FROM')
        target = self.expect('IDENTIFIER').text
        self.match('PERIOD')
        return ast.Subtract(value=value, target=target)

    def parse_write(self) -> ast.Write:
        self.expect('WRITE')
        value = self.parse_expression()
        self.match('PERIOD')
        return ast.Write(value=value)

    def parse_if(self) -> ast.If:
        self.expect('IF')
        condition = self.parse_condition()
        self.match('THEN')
        self.match('PERIOD')
        branches: List[ast.IfBranch] = [ast.IfBranch(condition=condition, body=self.parse_block(('ELSE', 'ELSEIF', 'ENDIF')))]
        else_branch: Optional[List[ast.Node]] = None
        while self.match('ELSEIF'):
            cond = self.parse_condition()
            self.match('THEN')
            self.match('PERIOD')
            body = self.parse_block(('ELSE', 'ELSEIF', 'ENDIF'))
            branches.append(ast.IfBranch(condition=cond, body=body))
        if self.match('ELSE'):
            self.match('PERIOD')
            else_branch = self.parse_block(('ENDIF',))
        self.expect('ENDIF')
        self.match('PERIOD')
        return ast.If(branches=branches, else_branch=else_branch)

    def parse_while(self) -> ast.While:
        self.expect('WHILE')
        condition = self.parse_condition()
        self.match('DO')
        body = self.parse_block(('ENDWHILE',))
        self.expect('ENDWHILE')
        self.match('PERIOD')
        return ast.While(condition=condition, body=body)

    def parse_do(self) -> ast.Do:
        self.expect('DO')
        iterations: Optional[ast.Expression] = None
        if self.current().type in {'INTEGER', 'IDENTIFIER', 'LPAREN'}:
            iterations = self.parse_expression()
        self.match('TIMES')
        self.match('PERIOD')
        body = self.parse_block(('ENDDO',))
        self.expect('ENDDO')
        self.match('PERIOD')
        return ast.Do(iterations=iterations, body=body)

    def parse_perform(self) -> ast.Perform:
        self.expect('PERFORM')
        name = self.expect('IDENTIFIER').text
        self.match('PERIOD')
        return ast.Perform(name=name)

    def parse_form(self) -> ast.Form:
        self.expect('FORM')
        name = self.expect('IDENTIFIER').text
        self.match('PERIOD')
        body = self.parse_block(('ENDFORM',))
        self.expect('ENDFORM')
        self.match('PERIOD')
        return ast.Form(name=name, body=body)

    def parse_block(self, end_tokens: tuple[str, ...]) -> List[ast.Node]:
        statements: List[ast.Node] = []
        while self.current().type not in end_tokens:
            statements.append(self.parse_statement())
        return statements

    # ------------------------------------------------------------------
    # expressions / conditions
    # ------------------------------------------------------------------
    def parse_condition(self) -> ast.Expression:
        return self.parse_or()

    def parse_or(self) -> ast.Expression:
        node = self.parse_and()
        while self.match('OR'):
            right = self.parse_and()
            node = ast.BinaryOp(left=node, operator='OR', right=right)
        return node

    def parse_and(self) -> ast.Expression:
        node = self.parse_not()
        while self.match('AND'):
            right = self.parse_not()
            node = ast.BinaryOp(left=node, operator='AND', right=right)
        return node

    def parse_not(self) -> ast.Expression:
        if self.match('NOT'):
            operand = self.parse_not()
            return ast.UnaryOp(operator='NOT', operand=operand)
        return self.parse_relation()

    def parse_relation(self) -> ast.Expression:
        left = self.parse_expression()
        if self.match('IS'):
            negate = self.match('NOT') is not None
            self.expect('INITIAL')
            return ast.IsInitial(operand=left, negate=negate)
        if self.current().type in {'EQ', 'NEQ', 'LT', 'GT', 'LE', 'GE'}:
            op = self.current().type
            self.position += 1
            right = self.parse_expression()
            return ast.Comparison(left=left, operator=op, right=right)
        return left

    def parse_expression(self) -> ast.Expression:
        node = self.parse_term()
        while True:
            if self.match('PLUS'):
                node = ast.BinaryOp(left=node, operator='+', right=self.parse_term())
            elif self.match('MINUS'):
                node = ast.BinaryOp(left=node, operator='-', right=self.parse_term())
            else:
                break
        return node

    def parse_term(self) -> ast.Expression:
        node = self.parse_factor()
        while True:
            if self.match('STAR'):
                node = ast.BinaryOp(left=node, operator='*', right=self.parse_factor())
            elif self.match('SLASH'):
                node = ast.BinaryOp(left=node, operator='/', right=self.parse_factor())
            else:
                break
        return node

    def parse_factor(self) -> ast.Expression:
        if self.match('PLUS'):
            return self.parse_factor()
        if self.match('MINUS'):
            return ast.UnaryOp(operator='-', operand=self.parse_factor())
        if self.match('LPAREN'):
            expr = self.parse_condition()
            self.expect('RPAREN')
            return expr
        token = self.current()
        if token.type == 'INTEGER':
            self.position += 1
            return ast.Literal(value=int(token.text))
        if token.type == 'STRING':
            self.position += 1
            return ast.Literal(value=token.text)
        if token.type in {'TRUE', 'FALSE'}:
            self.position += 1
            return ast.Literal(value=(token.type == 'TRUE'))
        if token.type == 'IDENTIFIER':
            self.position += 1
            return ast.Identifier(name=token.text)
        raise ParseError(f'Unexpected token {token.type} in expression')


def parse(text: str) -> ast.Program:
    return Parser.parse(text)
