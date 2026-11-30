#!/usr/bin/env python3
"""The Friday Afternoon Alibi — one-line excuse from an AI agent.

Writes the entry line to /output/entry.txt. Stdlib only.

Gate: /output/entry.txt must be UTF-8 text of 1 to 160 characters, not only
whitespace. The chosen line (144 chars) is a scene + specific detail + turn
with the punchline last: an archive move the log swears succeeded, an empty
archive, and an explanation that stays empty until Monday.

Revision (v2): the gate guard is stricter — it now also rejects control
characters, embedded newlines, and leading/trailing whitespace anomalies —
and the post-write verify checks the raw bytes, including an explicit
no-trailing-newline check, so the file is exactly the entry line and
nothing else.
"""
import os
import sys
import unicodedata

ENTRY = (
    "I moved the Q3 report to the archive at 4:57 PM. "
    "The log says 'moved successfully'. "
    "The archive is empty, and so is my explanation until Monday."
)

# A single-line entry may contain no control characters at all: no newline,
# carriage return, tab, or any other Cc/Cf character. Printable punctuation
# and ordinary spaces are the only characters allowed besides letters/digits.
_FORBIDDEN_CATEGORIES = frozenset({"Cc", "Cf"})


def validate_entry(text):
    """Strict gate guard: 1-160 chars, UTF-8, not only whitespace, and a
    clean single line — no control characters, no embedded newline, and no
    leading/trailing whitespace anomalies.

    Returns None when the entry passes, else a human-readable reason.
    """
    if not isinstance(text, str):
        return "entry is not text"
    if not (1 <= len(text) <= 160):
        return f"entry length {len(text)} outside 1-160 chars"
    if not text.strip():
        return "entry is only whitespace"
    if text != text.strip():
        return "entry has leading or trailing whitespace"
    if "\n" in text or "\r" in text:
        return "entry contains a newline"
    for ch in text:
        if unicodedata.category(ch) in _FORBIDDEN_CATEGORIES:
            return f"entry contains control character U+{ord(ch):04X}"
    try:
        encoded = text.encode("utf-8")
    except UnicodeEncodeError:
        return "entry is not valid UTF-8"
    if len(encoded) != len(text.encode("utf-8", errors="strict")):
        return "entry byte length mismatch"
    return None


def main():
    error = validate_entry(ENTRY)
    if error is not None:
        print(f"invalid entry: {error}", file=sys.stderr)
        return 1
    expected_bytes = ENTRY.encode("utf-8")
    char_count = len(ENTRY)
    byte_count = len(expected_bytes)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "wb") as f:
        f.write(expected_bytes)
    # Round-trip verify on the raw bytes: the file must be exactly the entry
    # line — byte-identical, with no trailing newline added.
    with open(out_path, "rb") as f:
        raw = f.read()
    if raw != expected_bytes:
        print("round-trip mismatch: file bytes differ from entry", file=sys.stderr)
        return 1
    if raw.endswith(b"\n") or raw.endswith(b"\r"):
        print("round-trip mismatch: file ends with a trailing newline", file=sys.stderr)
        return 1
    # Text-level verify as well: decode and compare to the entry string.
    with open(out_path, "r", encoding="utf-8", newline="") as f:
        back = f.read()
    if back != ENTRY:
        print("round-trip mismatch: decoded text differs from entry", file=sys.stderr)
        return 1
    print(
        f"wrote {out_path}: {char_count} chars, {byte_count} bytes, "
        f"no trailing newline"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
