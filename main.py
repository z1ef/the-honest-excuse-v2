#!/usr/bin/env python3
"""The Honest Excuse v2 -- entry program for a make.fun one-liner bounty.

Competition: u-jackxyz72-the-honest-excuse-edcdb268 (program/v1).

The grader runs this file with stdin closed and never reads stdout, so
everything travels through the file channel: the excuse is written to
/output/entry.txt and the sealed gate checks that it is UTF-8 text of
1 to 280 characters. The text is fixed, so both grading runs produce
byte-identical output.

Why this excuse (v2, replacing the v1 "finished it in my head" line):
the confession is self-incriminating and meeting-adjacent. The speaker
names the boss in the room (Priya), gives one exact timestamp (10:15)
and one exact amount (the $4,800 renewal), and admits to a social fact
that cannot be taken back: in front of the client, they told Chen the
work was done and that Priya had signed off. The lie stood all day
because unwinding it would have killed the renewal -- a motive a boss
can grudgingly recognise -- while the file itself is still just its
title. No stock traffic, no sick pet, no respectable exit.
"""

import os
import sys

# The single sentence the judge reads. One confession arc: the 10:15
# claim in front of the client, the lie protected all day to save the
# $4,800 renewal, then the payoff that the file is only its title.
# No trailing newline is written, so the file holds exactly these
# characters.
EXCUSE = (
    "Sorry, Priya \u2014 at 10:15 I told Chen, in front of the client, "
    "that it was done and you'd signed off, so I let that lie stand "
    "all day rather than kill the $4,800 renewal; the file is still "
    "just its title."
)

# Bounds from the competition gate (competition.yaml / RULES.txt):
# /output/entry.txt must be UTF-8, at least 1 and at most 280
# characters, and not only whitespace.
SHORTEST_ALLOWED = 1
LONGEST_ALLOWED = 280


def validate(text: str) -> None:
    """Refuse to ship anything the gate would reject.

    Failing loudly here is better than handing the judge a truncated
    or malformed line: an invalid entry scores nothing at all.
    """
    length = len(text)
    if length < SHORTEST_ALLOWED or length > LONGEST_ALLOWED:
        raise ValueError(
            f"excuse is {length} characters; the gate allows "
            f"{SHORTEST_ALLOWED} to {LONGEST_ALLOWED}"
        )
    if text.strip() == "":
        raise ValueError("excuse is only whitespace")
    if text != text.strip():
        # The judge reads the file exactly as submitted; leading or
        # trailing whitespace would spend gate characters on nothing.
        raise ValueError("excuse has leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("excuse must stay on one line")
    # Round-trip through UTF-8 so what the grader decodes is exactly
    # what was validated here, character for character.
    if text.encode("utf-8").decode("utf-8") != text:
        raise ValueError("excuse does not survive a UTF-8 round trip")


def write_entry() -> str:
    """Write the excuse to /output/entry.txt and return its path."""
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    destination = os.path.join(folder, "entry.txt")
    # Only this file is touched. The output directory itself belongs
    # to the grader (root-owned, while this process runs as uid
    # 65534), so chmod/rmtree/rename on the directory would raise
    # EPERM and fail the run; writing our own file inside it is safe.
    with open(destination, "w", encoding="utf-8", newline="") as handle:
        handle.write(EXCUSE)
    return destination


def confirm_written(destination: str) -> None:
    """Read the file back and require an exact match."""
    with open(destination, "r", encoding="utf-8", newline="") as handle:
        written = handle.read()
    if written != EXCUSE:
        raise ValueError("entry.txt on disk differs from the excuse")


def main() -> int:
    validate(EXCUSE)
    confirm_written(write_entry())
    return 0


if __name__ == "__main__":
    sys.exit(main())
