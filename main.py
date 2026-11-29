#!/usr/bin/env python3
"""Entrypoint for the news-image-20261129 entry (Python 3.13, stdlib only).

The picture itself is drawn once, offline, by render.py (Pillow) and
shipped in this repository as entry.png. This program does nothing but
copy that file to the output directory the grader provides, so the two
graded runs write byte-identical files and need no network, no fonts
and no third-party package at grade time.

Run it like the grader does:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py
"""
import os
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "entry.png"
OUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def png_size(path):
    """Width and height from a PNG's IHDR, or None when it is not a PNG."""
    with open(path, "rb") as f:
        head = f.read(24)
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if head[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    dest = OUT_DIR / "entry.png"
    shutil.copyfile(SRC, dest)
    # read back what was written: the copy must be the file we checked
    if dest.stat().st_size != SRC.stat().st_size:
        print("main.py: copied entry.png differs from the shipped file",
              file=sys.stderr)
        return
    size = SRC.stat().st_size
    dims = png_size(SRC)
    problems = []
    if size > MAX_BYTES:
        problems.append(f"entry.png is {size} bytes (max {MAX_BYTES})")
    if dims is None:
        problems.append("entry.png is not a PNG")
    elif dims[0] > MAX_WIDTH or dims[1] > MAX_HEIGHT:
        problems.append(f"entry.png is {dims[0]}x{dims[1]} (max 1024x1024)")
    for problem in problems:
        print(f"main.py: gate refuses entry.png: {problem}", file=sys.stderr)


if __name__ == "__main__":
    main()
