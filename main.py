#!/usr/bin/env python3
"""Out-of-Office One-Liner Showdown — make.fun entry.

Writes a single one-line out-of-office auto-reply to <output dir>/entry.txt
(output dir from MAKEFUN_OUTPUT_DIR, default /output). Python 3.13,
standard library only, deterministic, no network, no input files.

Run with --check to print the line, its character and byte counts, and
verify the gate: 1-120 characters, a single line, valid UTF-8.
"""

import os
import subprocess
import sys
import tempfile

LINE = "I'm away until Monday, somewhere with no Wi-Fi and excellent snacks. I'll reply the moment I'm back — crumbs and all."


def write_entry(out_dir: str) -> bytes:
    """Write the entry line to <out_dir>/entry.txt and return the bytes."""
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(LINE)
    with open(path, "rb") as fh:
        return fh.read()


def self_test() -> int:
    """Determinism self-test: run the program twice into two temp dirs
    and compare the bytes. Prints PASS/FAIL and returns the exit code."""
    expected = LINE.encode("utf-8")
    results: list[bytes] = []
    for _ in range(2):
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, MAKEFUN_OUTPUT_DIR=tmp)
            proc = subprocess.run(
                [sys.executable, os.path.abspath(__file__)],
                env=env, capture_output=True, text=True,
            )
            if proc.returncode != 0:
                print(f"FAIL: run exited {proc.returncode}: {proc.stderr.strip()}")
                return 1
            results.append(
                open(os.path.join(tmp, "entry.txt"), "rb").read()
            )
    if results[0] != results[1]:
        print("FAIL: two runs produced different bytes")
        return 1
    if results[0] != expected:
        print("FAIL: written bytes differ from the entry line")
        return 1
    print(f"self-test: PASS (2 runs, {len(expected)} bytes, identical)")
    return 0


def check(line: str) -> list[str]:
    """Return a list of gate failures (empty when the line is valid)."""
    problems: list[str] = []
    if not 1 <= len(line) <= 120:
        problems.append(f"length {len(line)} chars is outside 1-120")
    if not line.strip():
        problems.append("line is only whitespace")
    if "\n" in line or "\r" in line:
        problems.append("line is not a single line")
    try:
        line.encode("utf-8")
    except UnicodeEncodeError as exc:
        problems.append(f"not valid UTF-8: {exc}")
    return problems


def main(argv: list[str]) -> int:
    if "--self-test" in argv:
        return self_test()

    if "--check" in argv:
        problems = check(LINE)
        print(f"line: {LINE}")
        print(f"chars: {len(LINE)}")
        print(f"bytes: {len(LINE.encode('utf-8'))}")
        print(f"lines: {LINE.count(chr(10)) + 1}")
        print(f"utf-8: valid")
        if problems:
            for problem in problems:
                print(f"FAIL: {problem}")
            return 1
        print("check: PASS")
        return 0

    problems = check(LINE)
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}", file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    written = write_entry(out_dir)
    expected = LINE.encode("utf-8")
    # Tightened verification: byte length, exact bytes, and a fresh
    # re-read must all agree with the entry line, or fail loudly.
    if len(written) != len(expected):
        print(f"FAIL: written file is {len(written)} bytes, "
              f"expected {len(expected)}", file=sys.stderr)
        return 1
    if written != expected:
        print("FAIL: written bytes differ from the entry line", file=sys.stderr)
        return 1
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "r", encoding="utf-8", newline="") as fh:
        if fh.read() != LINE:
            print("FAIL: re-reading entry.txt did not yield the entry line",
                  file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
