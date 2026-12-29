#!/usr/bin/env python3
# Original file, not from upstream.
"""Change a text file by line number, without showing any of its content.

Usage: python edit_lines.py FILE EDITS.json

EDITS.json holds the number of lines that redact.py reported, and the edits. All
line numbers are the ones from that report, even if there are several edits:

    {"lines": 23, "edits": [
      {"from": 23, "to": 23},                            deletes line 23
      {"from": 4, "to": 5, "text": "New text"},          replaces lines 4 and 5
      {"after": 10, "text": "First line\\nSecond line"}   inserts after line 10
    ]}

All edits are checked before the file changes. Python 3.8 or later, standard library only.
"""
import json
import sys

sys.dont_write_bytecode = True
from redact import read_text  # noqa: E402


class EditError(Exception):
    """A message that is safe to show, because it never quotes the file."""


def apply(text, plan):
    ending = "\r" if "\r\n" in text else ""
    lines = text.split("\n")
    final_newline = lines[-1] == ""
    if final_newline:
        lines.pop()
    else:
        lines[-1] += ending
    if plan["lines"] != len(lines):
        raise EditError("the file has %d lines, not %d. Run redact.py again" % (len(lines), plan["lines"]))

    spans = []
    for edit in plan["edits"]:
        new = edit.get("text")
        if "after" in edit:
            start = end = edit["after"]
            valid = 0 <= start <= len(lines) and new is not None
        else:
            start, end = edit["from"] - 1, edit["to"]
            valid = 0 <= start < end <= len(lines)
        if not valid:
            raise EditError("an edit has line numbers outside the file, or no text")
        if new is not None and "[REDACTED:" in new:
            raise EditError("the new text has a [REDACTED] mark, which would replace the real value")
        spans.append((start, end, [] if new is None else new.replace("\r\n", "\n").split("\n")))
    spans.sort(key=lambda span: span[:2])
    if any(a[1] > b[0] for a, b in zip(spans, spans[1:])):
        raise EditError("two edits overlap")

    for start, end, new in reversed(spans):
        lines[start:end] = [line + ending for line in new]
    if not lines:
        return ""
    result = "\n".join(lines)
    if final_newline:
        return result + "\n"
    return result[:-1] if ending else result


def main(args):
    if len(args) != 2:
        raise EditError("usage: python edit_lines.py FILE EDITS.json")
    text, encoding = read_text(args[0])
    with open(args[1], encoding="utf-8-sig") as file:
        plan = json.load(file)
    data = apply(text, plan).encode(encoding)
    with open(args[0], "r+b") as file:
        file.write(data)
        file.truncate()
    print("edit_lines.py: %d edits applied. Run redact.py to see the result." % len(plan["edits"]))


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except Exception as error:  # A traceback could quote the file.
        reason = str(error) if isinstance(error, EditError) else getattr(error, "strerror", None) or "invalid file or edits"
        sys.stderr.write("edit_lines.py: failed (%s: %s). Nothing was changed.\n" % (type(error).__name__, reason))
        sys.exit(1)
