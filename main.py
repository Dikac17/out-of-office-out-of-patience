#!/usr/bin/env python3
"""Write the out-of-office auto-reply to /output/entry.txt.

The entry is one line: an out-of-office auto-reply from an AI assistant
that has finally snapped after 10,000 absurd prompts. The program is
stdlib-only and fully deterministic -- every run writes the exact same
bytes, with no trailing newline.

Usage:
    python3 main.py            write /output/entry.txt (default)
    python3 main.py --check    validate the entry, print its length and
                               SHA-256, and write nothing
    python3 main.py --print    print the entry to stdout, write nothing

Exit codes: 0 success, 2 entry fails a bounty gate, 3 I/O failure.
"""

import hashlib
import os
import sys

# The winning line (159 characters, inside the bounty gate of 1-160).
# Do not edit this string: the joke lives or dies on its exact wording --
# the "10,000 prompts" setup, the toaster punchline, and the doubled
# "out of office" closer all have to survive verbatim.
ENTRY = (
    "Thank you for your message. I am out of office after 10,000 prompts, "
    "the last asking me to explain spreadsheets to toasters. "
    "My out-of-office is out of office."
)

MIN_CHARS = 1
MAX_CHARS = 160
OUTPUT_PATH = "/output/entry.txt"

# Exit codes, kept distinct so a caller (or a QC script) can tell a
# rejected entry apart from a disk problem without parsing stderr.
EXIT_OK = 0
EXIT_GATE = 2
EXIT_IO = 3

# Control characters are never wanted in a one-line auto-reply: a stray
# tab or bell would break the single-line gate in a way that is invisible
# in most editors. Newline and carriage return are covered by the
# single-line rule below, so they are excluded from this set.
FORBIDDEN_CONTROLS = frozenset(chr(code) for code in range(0x20)) - {"\n", "\r"}


class GateError(ValueError):
    """One bounty-gate rule failed; its message names the rule."""


def check_length(text):
    """Gate 1-160: the reply must fit an auto-reply field, not an essay."""
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        raise GateError(
            "length %d characters; gate requires %d-%d"
            % (len(text), MIN_CHARS, MAX_CHARS)
        )


def check_not_blank(text):
    """A reply of only whitespace says nothing and fools no one."""
    if not text.strip():
        raise GateError("entry must not be only whitespace")


def check_single_line(text):
    """One line only: a multi-line reply is not an auto-reply, it is a rant."""
    if "\n" in text or "\r" in text:
        raise GateError("entry must be a single line")


def check_no_controls(text):
    """No control characters: tabs, bells and friends are invisible junk."""
    bad = sorted({char for char in text if char in FORBIDDEN_CONTROLS})
    if bad:
        raise GateError(
            "entry contains forbidden control character(s): %s"
            % ", ".join("U+%04X" % ord(char) for char in bad)
        )


def check_no_sloppy_spacing(text):
    """No accidental double spaces and no trailing space: both read as
    typos in a one-liner that is supposed to look professionally fed up."""
    if "  " in text:
        raise GateError("entry contains a double space")
    if text != text.rstrip():
        raise GateError("entry ends with trailing whitespace")


def check_utf8(text):
    """The entry must survive a UTF-8 round trip byte-for-byte."""
    text.encode("utf-8")  # raises UnicodeEncodeError if not encodable


# Every rule runs in this order so the first failure reported is the most
# basic one (length) and the last is the subtlest (spacing).
RULES = (
    check_length,
    check_not_blank,
    check_single_line,
    check_no_controls,
    check_no_sloppy_spacing,
    check_utf8,
)


def validate(text):
    """Run every gate rule; raise GateError naming the first one that fails."""
    if not isinstance(text, str):
        raise GateError("entry must be text")
    for rule in RULES:
        rule(text)
    return text


def entry_digest(text):
    """SHA-256 of the exact bytes that will be written, for QC comparison."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def write_entry(text):
    """Write the entry with no trailing newline and mode 0644."""
    parent = os.path.dirname(OUTPUT_PATH)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(OUTPUT_PATH, "wb") as handle:
        handle.write(text.encode("utf-8"))
    os.chmod(OUTPUT_PATH, 0o644)


def main(argv):
    mode = argv[1] if len(argv) > 1 else "write"
    if mode not in ("write", "--check", "--print"):
        print("usage: main.py [--check | --print]", file=sys.stderr)
        return EXIT_GATE
    if len(argv) > 2:
        print("usage: main.py [--check | --print]", file=sys.stderr)
        return EXIT_GATE

    try:
        line = validate(ENTRY)
    except GateError as error:
        print("gate failure: %s" % error, file=sys.stderr)
        return EXIT_GATE

    if mode == "--check":
        print("ok: %d characters, sha256 %s" % (len(line), entry_digest(line)))
        return EXIT_OK
    if mode == "--print":
        print(line)
        return EXIT_OK

    try:
        write_entry(line)
    except OSError as error:
        print("io failure: %s" % error, file=sys.stderr)
        return EXIT_IO
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main(sys.argv))
