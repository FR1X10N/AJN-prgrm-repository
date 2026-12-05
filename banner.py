#!/usr/bin/python3
"""Startup banner shown once when the program starts.

Owner: alicanli09

Only plain ASCII is used, so the banner also works in older Windows
consoles that cannot print special Unicode characters.
"""

PROGRAM_NAME = "pwned.py"
VERSION = "1.0.0"
DESCRIPTION = "Check passwords against known data breaches (Have I Been Pwned)"

# GitHub usernames only - no real names or email addresses.
MAINTAINERS = ["alicanli09", "joCSM", "FR1X10N"]

USAGE = [
    ("Check a password (User Mode):", "python ."),
    ("Use a company policy:", "python . --company-mode --policy policy.json"),
    ("Show all options:", "python . --help"),
]

WIDTH = 72


def _framed(text=""):
    """Return one banner line with a border on both sides."""
    return "| " + text.ljust(WIDTH - 4) + " |"


def build_banner():
    """Return the complete banner as one string."""
    border = "+" + "-" * (WIDTH - 2) + "+"

    lines = [
        border,
        _framed(f"{PROGRAM_NAME}  v{VERSION}"),
        _framed(DESCRIPTION),
        border,
        _framed("Your password never leaves this computer: only the first"),
        _framed("5 characters of its SHA-1 hash are sent (k-anonymity)."),
        _framed(),
        _framed("Usage:"),
    ]
    for explanation, command in USAGE:
        lines.append(_framed("  " + explanation))
        lines.append(_framed("      " + command))
    lines += [
        _framed(),
        _framed("Exit at any time with Ctrl+C."),
        _framed("Maintainers: " + ", ".join(MAINTAINERS)),
        border,
    ]
    return "\n".join(lines)


def print_banner():
    """Print the startup banner."""
    print(build_banner())
    print()


if __name__ == "__main__":
    print_banner()
