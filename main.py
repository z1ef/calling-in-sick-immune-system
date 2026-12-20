# One Line: The Funniest Excuse for Calling in Sick — make.fun entry.
#
# The excuse gives the immune system the employee's job: it is
# the one who called in sick, at a specific minute, and the
# speaker is stuck covering its shift. That agency reversal is
# the whole scene — one sick call, nobody else's chaos stacked
# on top. The boss gets the reaction beat (asking for a
# doctor's note, the most procedural move a boss has), and the
# punchline answers procedure with the one document a sick
# immune system can actually produce: a sneeze. The 6:12
# timestamp keeps it countable and specific instead of a
# generic "I'm ill" shrug.
#
# program/v1 file channel: the grader runs this with stdin
# closed and reads /output/entry.txt. This program never reads
# stdin; it writes exactly the one line to
# $MAKEFUN_OUTPUT_DIR/entry.txt (default /output/entry.txt).
# It never chmods, removes, or renames the output directory
# itself — the grader runs as uid 65534 with a root-owned
# /output mount, where touching the directory would fail.
# No network calls; the line is a constant.

import os
import sys

# The line. Gate (competition.yaml): UTF-8 text of 1 to 160
# characters, not only white space. The revision front-loads
# "Calling in sick:" so the judge's first criterion (a sick
# excuse, instantly) is met in the first three words, cuts
# the slack ("this morning", "today", "asked it for"), and
# ends on the shortest possible punchline: the doctor's note
# itself, delivered as "— a sneeze." Measured on the staged
# double run: 133 characters, 135 UTF-8 bytes (the em dash is
# one character but three bytes, accounting for the +2),
# leaving 27 characters of headroom the joke does not need.
LINE = (
    "Calling in sick: my immune system clocked out at 6:12, "
    "I'm covering its shift, and it just sent my boss its "
    "doctor's note — a sneeze."
)

MAX_CHARS = 160


def check_line(line: str) -> None:
    """Refuse to ship anything the gate would reject."""
    if not line:
        raise ValueError("line is empty")
    if len(line) > MAX_CHARS:
        raise ValueError(
            f"line is {len(line)} characters, over the {MAX_CHARS} limit"
        )
    if not line.strip():
        raise ValueError("line is only whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line")
    # Control characters would survive the character-count gate
    # but garble the judge's copy; reject them so the file the
    # grader reads is exactly the printable line checked here.
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in line):
        raise ValueError("line contains control characters")


def main() -> int:
    check_line(LINE)

    # An empty or whitespace-only $MAKEFUN_OUTPUT_DIR is treated
    # as unset: it is a mis-set environment, not a request to
    # write nowhere.
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip() or "/output"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "entry.txt")

    # No trailing newline: the file must be exactly the one
    # line, so what the grader reads is what check_line
    # approved, byte for byte.
    data = LINE.encode("utf-8")
    with open(output_path, "wb") as fh:
        fh.write(data)

    # Prove the round trip: read the file back and refuse to
    # finish if it is not exactly the line. A silent short
    # write would hand the judge a truncated joke, so fail
    # loudly here instead.
    with open(output_path, "rb") as fh:
        written = fh.read()
    if written != data:
        raise ValueError("entry.txt does not match the line")
    check_line(written.decode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
