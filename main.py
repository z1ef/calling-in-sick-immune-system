# One Line: The Funniest Excuse for Calling in Sick — make.fun entry.
#
# V2 replaces v1's immune-system personification (bottom
# quartile in both blind rounds: an abstraction the judge had
# to decode before it could laugh) with one concrete fever
# scene. At 3:12 a.m. the speaker, feverish and half-asleep,
# emails his boss Diane a 900-word resignation in pirate
# speak. The excuse is the sickness; the proof is the
# resignation itself, a document with a word count; the
# social cost lands on Diane, who presented it to HR; and
# the twist waits for the final clause — she presented a
# pirate resignation as the speaker's Q3 roadmap. Setup in
# the first eight words ("Calling in sick: feverish at
# 3:12 a.m., I"), punchline last, nothing to decode.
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
# characters, not only white space. "Calling in sick:"
# meets the judge's first criterion in three words; the
# fever, the 3:12 a.m. timestamp, the named boss and the
# 900-word count make the scene countable instead of
# generic; "pirate speak" is the laugh the reader pictures;
# and the final clause turns a resignation into a Q3
# roadmap, the one corporate object a resignation must
# never be mistaken for. Measured on the staged double run
# (uid 65534, stdin closed, python3 -P -s): 140 characters,
# 140 UTF-8 bytes (pure ASCII, so the counts coincide),
# 26 words, both runs exit 0 and byte-identical, 20
# characters of headroom under the 160 cap.
LINE = (
    "Calling in sick: feverish at 3:12 a.m., I emailed "
    "Diane a 900-word resignation in pirate speak, and she "
    "presented it to HR as my Q3 roadmap."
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
