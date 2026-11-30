#!/usr/bin/env python3
"""The Funniest Deadline Excuse — make.fun entry (program/v1).

Writes a single line of text (at most 120 characters) to /output/entry.txt:
the funniest excuse a human gives for missing a deadline.
No network, no secrets, no dependencies — stdlib only.

Hardening in this revision:
- the entry line is validated before anything is written (length,
  single-line, printable, no control characters);
- the file is written DIRECTLY to /output/entry.txt with a plain
  open/write/close, so it is created with the default mode (0644 under
  a normal umask) and stays world-readable; an explicit chmod 0644
  after the write guarantees that even under a restrictive umask;
- after writing, the file is read back and byte-compared against the
  expected line — a mismatch fails loudly instead of silently grading
  the wrong text.

Why no temp file + rename (fix for the rejected submission 01a22d30):
the previous revision wrote via tempfile.mkstemp() + os.replace().
mkstemp() creates its temp file with mode 0600, and os.replace() keeps
that mode on the final file — so /output/entry.txt ended up mode 0600
owned by the program user (65534), and the grader/scorer, reading as a
different user, could not read it. The server rejected the submission
on check `run_completes` for exactly that reason. A direct write
creates the file with the default mode, which is what the grader
expects (the sibling entry that passed grading writes the same way).
"""

import hashlib
import os
import sys

LINE = "I finished it, then my two-year-old deleted it, then looked me dead in the eye and said 'again'."

# The competition gate requires 1-120 characters, a single line.
MIN_LENGTH = 1
MAX_LENGTH = 120

# Default output; overridable for local testing via MAKEFUN_OUTPUT_PATH.
DEFAULT_OUTPUT_PATH = "/output/entry.txt"


def validate_line(line: str) -> None:
    """Reject any line the competition gate would refuse, before writing.

    Raises ValueError with a specific reason on the first problem found.
    """
    if not isinstance(line, str):
        raise ValueError(f"entry line must be str, got {type(line).__name__}")
    if not (MIN_LENGTH <= len(line) <= MAX_LENGTH):
        raise ValueError(
            f"entry line is {len(line)} characters, must be "
            f"{MIN_LENGTH}-{MAX_LENGTH}"
        )
    if "\n" in line or "\r" in line:
        raise ValueError("entry line must be a single line (no \\n or \\r)")
    bad = [c for c in line if ord(c) < 0x20 or ord(c) == 0x7F]
    if bad:
        raise ValueError(
            f"entry line contains control characters: {[hex(ord(c)) for c in bad]}"
        )
    if line != line.strip():
        raise ValueError("entry line must not have leading/trailing whitespace")
    if not line[-1] in ".!?":
        raise ValueError("entry line should end with sentence punctuation")


def write_entry(line: str, output_path: str) -> None:
    """Write *line* directly to *output_path*, then verify it.

    Plain open/write/close (no temp file, no rename): the file is
    created with the default mode, so it stays readable by the grader.
    An explicit chmod 0644 follows, so the file is world-readable
    even if the runtime umask is restrictive (a plain write under
    umask 0007 would otherwise come out 0660). Creates the parent
    directory first, then reads the result back and byte-compares it
    with the expected content.
    """
    directory = os.path.dirname(output_path) or "."
    os.makedirs(directory, exist_ok=True)
    expected = line.encode("utf-8")
    # Direct write on purpose: no mkstemp/os.replace here. mkstemp
    # creates mode 0600, and a rename would carry that mode onto the
    # final file, making it unreadable to the grader (see docstring).
    with open(output_path, "wb") as f:
        f.write(expected)
        f.flush()
        os.fsync(f.fileno())
    os.chmod(output_path, 0o644)
    # Read-back verification: the file on disk must be exactly the line.
    with open(output_path, "rb") as f:
        actual = f.read()
    if actual != expected:
        raise ValueError(
            f"verification failed: wrote {len(expected)} bytes, "
            f"read back {len(actual)} bytes"
        )


def main() -> int:
    output_path = os.environ.get("MAKEFUN_OUTPUT_PATH") or DEFAULT_OUTPUT_PATH
    try:
        validate_line(LINE)
        write_entry(LINE, output_path)
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    digest = hashlib.sha256(LINE.encode("utf-8")).hexdigest()
    print(
        f"wrote {len(LINE)} chars ({len(LINE.encode('utf-8'))} bytes) "
        f"to {output_path} sha256={digest}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
