#!/usr/bin/env python3
"""Taste of Home: One Line, One Trick.

Writes one home recipe line to /output/entry.txt: a named dish and
the single trick that makes it taste like home. The competition
gate accepts UTF-8 text of 1 to 200 characters, not only white
space, so the line is validated here before it is written, and the
written file is read back and checked byte for byte.
Standard library only, deterministic, no network.
"""

import hashlib
import os
import sys

# The dish is Mum's dan dan noodles. Her trick: the chilli oil is
# not ready when it turns red, it is ready when the fumes off the
# wok set the whole kitchen coughing -- she calls that cough proof
# the huajiao (Sichuan pepper) went in fresh, and only then does
# the glossy red oil go over the sesame paste and crisp pork.
LINE = (
    "Mum's dan dan noodles taste like home because she fries chilli "
    "oil until the kitchen coughs, spoons the glossy red over sesame "
    "paste and crisp pork, and calls the cough proof the huajiao "
    "is fresh."
)

MIN_CHARS = 1
MAX_CHARS = 200
OUTPUT_PATH = "/output/entry.txt"


def validate(line):
    """Return a list of gate problems with the line (empty if fine)."""
    problems = []
    if not line.strip():
        problems.append("line is empty or only white space")
    if len(line) < MIN_CHARS:
        problems.append("line is shorter than %d character" % MIN_CHARS)
    if len(line) > MAX_CHARS:
        problems.append(
            "line is %d characters, gate allows at most %d"
            % (len(line), MAX_CHARS)
        )
    if "\n" in line or "\r" in line:
        problems.append("line must be a single line")
    try:
        line.encode("utf-8")
    except UnicodeEncodeError as exc:
        problems.append("line is not encodable as UTF-8: %s" % exc)
    return problems


def write_entry(line, path=OUTPUT_PATH):
    """Write the line plus a trailing newline, creating the folder."""
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(line + "\n")


def verify_written(line, path=OUTPUT_PATH):
    """Read the output back; return its sha256, or raise ValueError."""
    with open(path, "rb") as handle:
        raw = handle.read()
    expected = (line + "\n").encode("utf-8")
    if raw != expected:
        raise ValueError(
            "output mismatch: wrote %d bytes, read back %d bytes"
            % (len(expected), len(raw))
        )
    text = raw.decode("utf-8")
    problems = validate(text.strip())
    if problems:
        raise ValueError("written text fails the gate: " + "; ".join(problems))
    return hashlib.sha256(raw).hexdigest()


def main():
    problems = validate(LINE)
    if problems:
        for problem in problems:
            print("gate check failed: " + problem, file=sys.stderr)
        return 1
    write_entry(LINE)
    try:
        digest = verify_written(LINE)
    except (OSError, ValueError) as exc:
        print("verification failed: %s" % exc, file=sys.stderr)
        return 1
    print("wrote %d characters to %s" % (len(LINE), OUTPUT_PATH))
    print("sha256: " + digest)
    print(LINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
