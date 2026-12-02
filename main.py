"""Write the entry line to the output directory.

Reads entry.txt next to this script, checks the bounty gate
(UTF-8 text, one line, at most 140 characters, no surrounding
whitespace), then copies it byte-identical to
$MAKEFUN_OUTPUT_DIR/entry.txt (default /output).
Standard library only.
"""

import os
import sys
from pathlib import Path

MAX_CHARS = 140


def fail(message: str) -> int:
    print(f"error: {message}", file=sys.stderr)
    return 1


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / "entry.txt"
    try:
        raw = source.read_bytes()
    except OSError as exc:
        return fail(f"cannot read {source}: {exc}")
    try:
        line = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        return fail(f"entry.txt is not valid UTF-8: {exc}")
    if not line.strip():
        return fail("entry is empty or only whitespace")
    if line != line.strip():
        return fail("entry must not have leading or trailing whitespace")
    if "\n" in line or "\r" in line:
        return fail("entry must be a single line")
    if len(line) > MAX_CHARS:
        return fail(
            f"entry is {len(line)} characters, over the "
            f"{MAX_CHARS}-character limit"
        )
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.txt"
    out_path.write_bytes(raw)
    if out_path.read_bytes() != raw:
        return fail("output does not match entry.txt")
    print(f"wrote {len(line)}-character entry to {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
