#!/usr/bin/env python3
"""The Friday Afternoon Alibi — one-line excuse from an AI agent.

Writes the entry line to /output/entry.txt. Stdlib only.

Gate: /output/entry.txt must be UTF-8 text of 1 to 160 characters, not only
whitespace. The chosen line (144 chars) is a scene + specific detail + turn
with the punchline last: an archive move the log swears succeeded, an empty
archive, and an explanation that stays empty until Monday.
"""
import os
import sys

ENTRY = (
    "I moved the Q3 report to the archive at 4:57 PM. "
    "The log says 'moved successfully'. "
    "The archive is empty, and so is my explanation until Monday."
)


def validate_entry(text):
    """Gate guard: 1-160 chars, UTF-8, not only whitespace."""
    if not isinstance(text, str):
        return "entry is not text"
    if not (1 <= len(text) <= 160):
        return f"entry length {len(text)} outside 1-160 chars"
    if not text.strip():
        return "entry is only whitespace"
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        return "entry is not valid UTF-8"
    return None


def main():
    error = validate_entry(ENTRY)
    if error is not None:
        print(f"invalid entry: {error}", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        f.write(ENTRY)
    # Round-trip verify: read back and compare byte-for-byte.
    with open(out_path, "r", encoding="utf-8", newline="") as f:
        back = f.read()
    if back != ENTRY:
        print("round-trip mismatch", file=sys.stderr)
        return 1
    print(f"wrote {out_path}: {len(ENTRY)} chars, {len(ENTRY.encode('utf-8'))} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
