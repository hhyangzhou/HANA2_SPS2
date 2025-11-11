from __future__ import annotations

import unittest

from abap_interpreter import interpret


class InterpreterTests(unittest.TestCase):
    def test_arithmetic_and_conditionals(self) -> None:
        source = """
        REPORT zsample.
        DATA lv_counter TYPE i VALUE 3.
        DATA lv_result TYPE i VALUE 0.

        DO lv_counter TIMES.
          ADD 2 TO lv_result.
        ENDDO.

        IF lv_result >= 6 THEN.
          WRITE 'OK'.
        ELSE.
          WRITE 'FAIL'.
        ENDIF.
        """
        output = interpret(source)
        self.assertEqual(output, ['OK'])

    def test_forms_and_perform(self) -> None:
        source = """
        DATA lv_value TYPE i VALUE 1.

        FORM increment.
          ADD 1 TO lv_value.
        ENDFORM.

        PERFORM increment.
        PERFORM increment.
        WRITE lv_value.
        """
        output = interpret(source)
        self.assertEqual(output, ['3'])


if __name__ == '__main__':  # pragma: no cover
    unittest.main()
