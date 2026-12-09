#!/usr/bin/env python3
"""Wi-Fi Password Punchline Sprint — one-line joke about Wi-Fi passwords.

Writes exactly one line of comedy to /output/entry.txt (via the
MAKEFUN_OUTPUT_DIR environment variable) and validates it against the
competition gate before writing:

  * UTF-8 text, 1 to 140 characters
  * a single line (no newline characters)
  * not only white space
  * no control characters
  * no leading or trailing white space
  * contains at least one letter

Stdlib only. Fully deterministic: the same line is produced on every run.

Usage:
  python3 main.py                 # write the entry
  python3 main.py --self-test     # run the gate edge-case checks
"""

import os
import sys

# --- The joke, assembled from three fragments ---------------------------
# Setup: the router still runs its factory default password.
# Turn: "admin" stops being a password and becomes a job title.
# Snap: the title only applies on the rare days the internet works,
# so the speaker's authority is as unreliable as the connection.
_SETUP = "The router's default password is 'admin',"
_TURN = " which is also what I call myself"
_SNAP = " on the rare days the internet works."

LINE = _SETUP + _TURN + _SNAP

MIN_CHARS = 1
MAX_CHARS = 140


def validate(text):
    """Return a list of gate violations (empty when the line is valid)."""
    problems = []
    if not isinstance(text, str):
        return ["not a string"]
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        problems.append(
            "length %d outside %d-%d characters" % (len(text), MIN_CHARS, MAX_CHARS)
        )
    if text != text.strip():
        problems.append("leading or trailing white space")
    if not text.strip():
        problems.append("only white space")
    if "\n" in text or "\r" in text:
        problems.append("more than one line")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        problems.append("contains control characters")
    if not any(ch.isalpha() for ch in text):
        problems.append("contains no letters")
    return problems


def main():
    problems = validate(LINE)
    if problems:
        sys.stderr.write("gate check failed: %s\n" % "; ".join(problems))
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    data = LINE.encode("utf-8")
    with open(path, "wb") as f:
        f.write(data)
    # Read back byte-for-byte and re-validate, so a bad write is caught here.
    with open(path, "rb") as f:
        round_trip = f.read()
    if round_trip != data:
        sys.stderr.write("round-trip mismatch: entry.txt differs from LINE\n")
        return 1
    if validate(round_trip.decode("utf-8")):
        sys.stderr.write("round-trip text failed the gate check\n")
        return 1
    print("wrote %s (%d chars)" % (path, len(LINE)))
    return 0


def self_test():
    """Gate edge cases: (text, expected_valid)."""
    cases = [
        (LINE, True),
        ("", False),                                  # empty
        (" ", False),                                 # only white space
        ("x" * 140, True),                            # exactly at the limit
        ("x" * 141, False),                           # one over the limit
        ("one line\ntwo lines", False),               # newline inside
        (" leading space", False),                    # leading white space
        ("trailing space ", False),                   # trailing white space
        ("tab\tinside", False),                       # control character
        ("12345", False),                             # no letters
        ("a", True),                                  # minimum valid
        ("Wi-Fi", True),                              # short valid line
        ("The router's default password is 'admin', which is also what "
         "I call myself on the rare days the internet works, and I defend "
         "that title fiercely.", False),
        # 144 chars: the same joke with a tail added, over the limit
        ("caf\u00e9 Wi-Fi", True),                     # non-ASCII letters OK
        ("emoji \U0001f600 test", True),               # emoji is not a control char
    ]
    failures = 0
    for text, expected in cases:
        valid = not validate(text)
        status = "ok " if valid == expected else "FAIL"
        if valid != expected:
            failures += 1
        print("%s %-60r valid=%s expected=%s" % (status, text[:60], valid, expected))
    print("self-test: %d/%d as expected" % (len(cases) - failures, len(cases)))
    return 1 if failures else 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        sys.exit(self_test())
    sys.exit(main())
