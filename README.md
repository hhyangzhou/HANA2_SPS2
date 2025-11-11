# ABAP 7.02 Interpreter Prototype

This repository contains a small, educational ABAP 7.02 interpreter written in
Python.  The project showcases how an ANTLR4 grammar (see
`abap_interpreter/grammar/Abap.g4`) can be paired with a hand-written parser and
runtime to execute a pragmatic subset of the SAP ABAP 7.02 language.

## Features

* Report metadata handling via the `REPORT` statement
* Global data declarations with optional type and initial value clauses
* Arithmetic and string expressions, including boolean expressions with `AND`,
  `OR`, and `NOT`
* Procedural control flow (`IF`, `DO`, and `WHILE`)
* Modularization through `FORM`/`ENDFORM` and `PERFORM`
* Basic built-in statements: `MOVE`, `ADD`, `SUBTRACT`, and `WRITE`

While the interpreter does not yet cover the entire ABAP 7.02 language, the
foundation is intentionally extensible.  Additional grammar rules and matching
Python semantics can be layered on top of the existing design.

## Running

```bash
python -m abap_interpreter path/to/program.abap
```

Alternatively, invoke the interpreter directly from Python:

```python
from abap_interpreter import interpret

source = """
REPORT zsample.
DATA value TYPE i VALUE 1.
WRITE value.
"""

print(interpret(source))
```

## Tests

Run the unit tests with:

```bash
python -m unittest discover -s abap_interpreter/tests
```
