from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List


@dataclass
class Token:
    type: str
    text: str
    position: int

    def __repr__(self) -> str:  # pragma: no cover - debugging helper
        return f"Token(type={self.type!r}, text={self.text!r}, position={self.position})"


class Tokenizer:
    """Simplistic tokenizer for a subset of the ABAP 7.02 language."""

    _KEYWORDS: Dict[str, str] = {
        "REPORT": "REPORT",
        "DATA": "DATA",
        "TYPE": "TYPE",
        "VALUE": "VALUE",
        "WRITE": "WRITE",
        "IF": "IF",
        "THEN": "THEN",
        "ENDIF": "ENDIF",
        "ELSE": "ELSE",
        "ELSEIF": "ELSEIF",
        "WHILE": "WHILE",
        "DO": "DO",
        "ENDWHILE": "ENDWHILE",
        "ENDDO": "ENDDO",
        "PERFORM": "PERFORM",
        "FORM": "FORM",
        "ENDFORM": "ENDFORM",
        "MOVE": "MOVE",
        "ADD": "ADD",
        "SUBTRACT": "SUBTRACT",
        "FROM": "FROM",
        "TO": "TO",
        "TIMES": "TIMES",
        "INITIAL": "INITIAL",
        "IS": "IS",
        "NOT": "NOT",
        "AND": "AND",
        "OR": "OR",
        "TRUE": "TRUE",
        "FALSE": "FALSE",
    }

    _SINGLE_CHAR_TOKENS = {
        '+': 'PLUS',
        '-': 'MINUS',
        '*': 'STAR',
        '/': 'SLASH',
        '(': 'LPAREN',
        ')': 'RPAREN',
        '.': 'PERIOD',
    }

    def __init__(self, text: str) -> None:
        self.text = text
        self.position = 0

    def tokenize(self) -> List[Token]:
        tokens: List[Token] = []
        while True:
            token = self._next_token()
            tokens.append(token)
            if token.type == 'EOF':
                break
        return tokens

    def _next_token(self) -> Token:
        self._skip_whitespace_and_comments()
        if self.position >= len(self.text):
            return Token('EOF', '', self.position)

        ch = self.text[self.position]

        if self.text.startswith('<>', self.position):
            self.position += 2
            return Token('NEQ', '<>', self.position - 2)
        if self.text.startswith('<=', self.position):
            self.position += 2
            return Token('LE', '<=', self.position - 2)
        if self.text.startswith('>=', self.position):
            self.position += 2
            return Token('GE', '>=', self.position - 2)

        if ch in self._SINGLE_CHAR_TOKENS:
            self.position += 1
            token_type = self._SINGLE_CHAR_TOKENS[ch]
            return Token(token_type, ch, self.position - 1)

        if ch in {'<', '>'}:
            self.position += 1
            token_type = 'LT' if ch == '<' else 'GT'
            return Token(token_type, ch, self.position - 1)

        if ch == '=':
            self.position += 1
            return Token('EQ', ch, self.position - 1)

        if ch.isdigit():
            start = self.position
            while self.position < len(self.text) and self.text[self.position].isdigit():
                self.position += 1
            return Token('INTEGER', self.text[start:self.position], start)

        if ch == '\'':
            start = self.position
            self.position += 1
            literal_chars: List[str] = []
            while self.position < len(self.text):
                current = self.text[self.position]
                if current == '\'':
                    self.position += 1
                    break
                literal_chars.append(current)
                self.position += 1
            else:
                raise SyntaxError(f"Unterminated string literal at position {start}")
            literal_text = ''.join(literal_chars)
            return Token('STRING', literal_text, start)

        if ch.isalpha() or ch == '_':
            start = self.position
            while self.position < len(self.text) and (self.text[self.position].isalnum() or self.text[self.position] == '_'):
                self.position += 1
            text = self.text[start:self.position]
            upper_text = text.upper()
            token_type = self._KEYWORDS.get(upper_text, 'IDENTIFIER')
            return Token(token_type, text, start)

        raise SyntaxError(f'Unexpected character {ch!r} at position {self.position}')

    def _skip_whitespace_and_comments(self) -> None:
        length = len(self.text)
        while self.position < length:
            ch = self.text[self.position]
            if ch in ' \t\r\n':
                self.position += 1
                continue
            if ch == '"':
                self.position += 1
                while self.position < length and self.text[self.position] not in '\r\n':
                    self.position += 1
                continue
            break


def tokenize(text: str) -> List[Token]:
    return Tokenizer(text).tokenize()
