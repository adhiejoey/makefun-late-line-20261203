"""Publish the late-line entry.

The entry lives in entry.txt next to this file. This script reads
those bytes, makes sure the text satisfies the bounty gate (valid
UTF-8, a single line of 1-140 characters, nothing but the line
itself), and then writes the very same bytes to
$MAKEFUN_OUTPUT_DIR/entry.txt, falling back to /output.

Only the Python standard library is used, so the script runs the
same way on any machine with Python 3.
"""

import os
import sys
from pathlib import Path

LIMIT = 140
DEFAULT_OUT = "/output"
SOURCE_NAME = "entry.txt"
DEST_NAME = "entry.txt"


class GateError(Exception):
    """Raised when the entry text fails one of the gate checks."""


def script_folder() -> Path:
    return Path(__file__).resolve().parent


def load_entry_bytes(folder: Path) -> bytes:
    source = folder / SOURCE_NAME
    try:
        return source.read_bytes()
    except FileNotFoundError:
        raise GateError(f"missing {SOURCE_NAME} beside main.py") from None
    except OSError as exc:
        raise GateError(f"could not read {source}: {exc}") from None


def decode_entry(raw: bytes) -> str:
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise GateError(f"{SOURCE_NAME} is not valid UTF-8: {exc}") from None


def validate_entry(text: str) -> None:
    if not text:
        raise GateError("entry is empty")
    if not text.strip():
        raise GateError("entry is only whitespace")
    if len(text) > LIMIT:
        raise GateError(
            f"entry is {len(text)} characters, "
            f"but the limit is {LIMIT}"
        )
    if "\n" in text or "\r" in text:
        raise GateError("entry must be one line, with no line breaks")
    if any(ord(ch) < 0x20 for ch in text):
        raise GateError("entry contains a control character")
    if text.strip() != text:
        raise GateError("entry must not start or end with whitespace")


def emit_entry(raw: bytes) -> Path:
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or DEFAULT_OUT)
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / DEST_NAME
    try:
        target.write_bytes(raw)
    except OSError as exc:
        raise GateError(f"could not write {target}: {exc}") from None
    if target.read_bytes() != raw:
        raise GateError("written output differs from entry.txt")
    return target


def run() -> int:
    folder = script_folder()
    try:
        raw = load_entry_bytes(folder)
        text = decode_entry(raw)
        validate_entry(text)
        target = emit_entry(raw)
    except GateError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"ok: {len(text)} characters written to {target}")
    return 0


if __name__ == "__main__":
    sys.exit(run())
