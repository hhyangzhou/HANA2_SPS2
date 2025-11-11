from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .runner import interpret


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Execute an ABAP source file.')
    parser.add_argument('source', help='Path to the ABAP source to execute')
    args = parser.parse_args(argv)

    path = Path(args.source)
    if not path.exists():
        parser.error(f'Source file {path} does not exist')

    try:
        output = interpret(path.read_text(encoding='utf8'))
    except Exception as exc:  # pragma: no cover - CLI convenience
        parser.exit(status=1, message=f"Error: {exc}\n")

    for line in output:
        print(line)
    return 0


if __name__ == '__main__':  # pragma: no cover
    sys.exit(main())
