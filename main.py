#!/usr/bin/env python3
"""Honest Job Rejection Email — Sharpest One-Line Translation Wins.

Writes one brutally honest sentence to /output/entry.txt.
Pure Python 3.13 stdlib, no third-party packages.
"""

import os
import stat
import tempfile

ENTRY = (
    "We had already chosen the internal candidate before you applied, "
    "so your five rounds were just theater for a decision made in week one."
)


def output_path() -> str:
    """Resolve the output directory the grader mounts (default /output)."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(out_dir, "entry.txt")


def validate(text: str) -> None:
    """Gate: UTF-8 text, 1-240 characters, not only whitespace."""
    if not isinstance(text, str):
        raise ValueError("entry must be a string")
    text.encode("utf-8")
    if not (1 <= len(text) <= 240):
        raise ValueError(f"entry must be 1-240 characters, got {len(text)}")
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    if "\n" in text:
        raise ValueError("entry must be a single sentence on one line")
    terminators = sum(text.count(c) for c in ".!?")
    if terminators != 1 or not text.rstrip().endswith((".", "!", "?")):
        raise ValueError("entry must be exactly one sentence")


def write_entry(text: str, path: str) -> None:
    """Write via a temp file in the same dir, rename, chmod 0644."""
    validate(text)
    data = text.encode("utf-8")
    directory = os.path.dirname(path)
    os.makedirs(directory, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        os.chmod(tmp, 0o644)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    os.chmod(path, 0o644)


def verify(path: str, expected: str) -> None:
    """Read back and verify byte-for-byte equality and mode 0644."""
    with open(path, "rb") as f:
        actual = f.read()
    if actual != expected.encode("utf-8"):
        raise ValueError("written bytes differ from entry text")
    mode = stat.S_IMODE(os.stat(path).st_mode)
    if mode != 0o644:
        raise ValueError(f"entry file mode is {oct(mode)}, expected 0o644")


def main() -> None:
    path = output_path()
    write_entry(ENTRY, path)
    verify(path, ENTRY)
    print(f"Gate: VALID ({len(ENTRY)} chars, 1-240, one sentence)")
    print(f"Wrote {len(ENTRY)} characters to {path}:")
    print(ENTRY)


if __name__ == "__main__":
    main()
