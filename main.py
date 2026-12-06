#!/usr/bin/env python3
"""Write the out-of-office auto-reply to /output/entry.txt.

The entry is one line: an out-of-office auto-reply from an AI assistant
that has finally snapped after 10,000 absurd prompts. The program is
stdlib-only and fully deterministic -- every run writes the exact same
bytes, with no trailing newline.
"""

import os
import sys

# The winning line (159 characters, inside the bounty gate of 1-160).
ENTRY = (
    "Thank you for your message. I am out of office after 10,000 prompts, "
    "the last asking me to explain spreadsheets to toasters. "
    "My out-of-office is out of office."
)

MIN_CHARS = 1
MAX_CHARS = 160
OUTPUT_PATH = "/output/entry.txt"


def validate(text):
    """Enforce the bounty gate: UTF-8, 1-160 chars, not only whitespace."""
    if not isinstance(text, str):
        raise SystemExit("entry must be text")
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        raise SystemExit(
            "entry is %d characters; gate requires %d-%d"
            % (len(text), MIN_CHARS, MAX_CHARS)
        )
    if not text.strip():
        raise SystemExit("entry must not be only whitespace")
    if "\n" in text or "\r" in text:
        raise SystemExit("entry must be a single line")
    text.encode("utf-8")  # raises if the text is not valid UTF-8
    return text


def main():
    line = validate(ENTRY)
    parent = os.path.dirname(OUTPUT_PATH)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(OUTPUT_PATH, "wb") as handle:
        handle.write(line.encode("utf-8"))
    os.chmod(OUTPUT_PATH, 0o644)
    return 0


if __name__ == "__main__":
    sys.exit(main())
