#!/usr/bin/env python3
"""The Pettiest Line a Program Ever Delivered — pettiest-line-02.

Writes one original line (max 140 chars) to /output/entry.txt.

The line:
    My inbox flagged my own email as spam, then asked if I wanted to block myself.

Angle: the program does not just misjudge you — it treats you as the
threat and then politely asks your permission to finish the job. The
punch word ("myself") lands last.

Python 3, standard library only, no network, fully deterministic:
every run produces byte-identical output.

Output directory resolution: $MAKEFUN_OUTPUT_DIR when set to a
non-empty, non-whitespace value, otherwise /output when writable,
otherwise ./output as a local fallback.

Self-check gate (before writing): the line must be 1-140 characters,
exactly one line, contain no link, and be valid UTF-8. After writing,
the file is re-read and verified byte-identical to the line, with no
trailing newline.
"""

import os
import sys

ENTRY = "My inbox flagged my own email as spam, then asked if I wanted to block myself."


def has_link(text: str) -> bool:
    """True when the text carries a link.

    v2 fix: v1 only rejected links carrying a scheme ("http://" /
    "https://"), so a schemeless link such as "www.example.com"
    passed the gate. A probe in this session ("see www.example.com
    now") was ACCEPTED by v1 when it should have been rejected.
    The check now also rejects "www." so schemeless links fail too.
    """
    lowered = text.lower()
    return "http://" in lowered or "https://" in lowered or "www." in lowered


def self_check(text: str) -> None:
    """Reject anything outside the gate before it ever reaches disk."""
    if not isinstance(text, str):
        raise ValueError("entry is not text")
    if not (1 <= len(text) <= 140):
        raise ValueError("entry must be 1-140 characters")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be exactly one line")
    if not text.strip():
        raise ValueError("entry must not be blank")
    if has_link(text):
        raise ValueError("entry must not contain a link")
    text.encode("utf-8")  # raises UnicodeEncodeError on lone surrogates


def resolve_output_dir() -> str:
    """Pick the output directory, in priority order."""
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env is not None and env.strip():
        return env
    try:
        os.makedirs("/output", exist_ok=True)
        probe = "/output/.makefun-write-test"
        with open(probe, "w", encoding="utf-8") as fh:
            fh.write("ok")
        os.remove(probe)
        return "/output"
    except OSError:
        return "./output"


def verify_written(path: str, expected: str) -> None:
    """Re-read the file and require it to be byte-identical to the line."""
    with open(path, "rb") as fh:
        data = fh.read()
    if data != expected.encode("utf-8"):
        raise ValueError("written entry does not match the line")
    if data.endswith(b"\n"):
        raise ValueError("written entry must not end with a newline")


def main() -> int:
    self_check(ENTRY)
    out_dir = resolve_output_dir()
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(ENTRY)
    verify_written(path, ENTRY)
    print(f"wrote {len(ENTRY)} chars to {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
