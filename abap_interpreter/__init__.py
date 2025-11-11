"""ABAP 7.02 interpreter prototype built on top of a hand-written parser.

The package exposes :func:`interpret` as a convenience entry point for
executing ABAP source code snippets.  The implementation is intentionally
light-weight and is designed to demonstrate how the accompanying ANTLR4
grammar can be consumed from Python.  The grammar itself lives under
``abap_interpreter/grammar/Abap.g4``.
"""

from .runner import interpret

__all__ = ["interpret"]
