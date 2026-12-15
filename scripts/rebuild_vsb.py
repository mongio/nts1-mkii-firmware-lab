#!/usr/bin/env python3
"""Rebuild an experimental NTS-1 mkII 1.3 updater container from local files."""

from __future__ import annotations

import argparse
import hashlib
import struct
from pathlib import Path
import sys


HEADER_SIZE = 0x100
IMAGE_SIZE = 0x7FC00
BODY_SIZE = 0x80000
VSB_SIZE = HEADER_SIZE + BODY_SIZE
ORIGINAL_VSB = "f49601e5addacbeab2ef9741dff6640d4914fefb5fd200115ddee761d276c1fd"
EXPECTED_VSB = "197dbf5128cfdad43bb870072a927f5784ab45082bb77d2b96edaf14e88f39f2"
BASE_SHA256 = "b63df176d3dc739e0e24aa66dcbe77a2edceec1d0cc4d02b3e2035dd6e9e3bbd"
PATCHED_SHA256 = "d08f3995dc24afe62920e2d344809f532a1eb1a374218f29fb1d196f2614304d"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original_vsb", type=Path, help="locally obtained official 1.3 VSB file")
    parser.add_argument("patched_raw", type=Path, help="patched 0x7FC00-byte raw firmware image")
    parser.add_argument("output_vsb", type=Path, help="path for the rebuilt experimental VSB")
    args = parser.parse_args()

    original = args.original_vsb.read_bytes()
    patched = args.patched_raw.read_bytes()

    if len(original) != VSB_SIZE:
        print(f"Unexpected VSB size: {len(original)} (expected {VSB_SIZE})", file=sys.stderr)
        return 2
    if sha256(original) != ORIGINAL_VSB:
        print("Unexpected original 1.3 VSB hash", file=sys.stderr)
        return 2
    if sha256(original[HEADER_SIZE : HEADER_SIZE + IMAGE_SIZE]) != BASE_SHA256:
        print("The VSB does not contain the expected NTS-1 mkII 1.3 payload", file=sys.stderr)
        return 2
    if len(patched) != IMAGE_SIZE or sha256(patched) != PATCHED_SHA256:
        print("The patched raw image has an unexpected size or SHA-256", file=sys.stderr)
        return 3

    output_path = args.output_vsb.resolve()
    if output_path in {args.original_vsb.resolve(), args.patched_raw.resolve()}:
        print("Refusing to overwrite an input file", file=sys.stderr)
        return 4

    rebuilt = bytearray(original)
    rebuilt[HEADER_SIZE : HEADER_SIZE + IMAGE_SIZE] = patched
    if rebuilt[:HEADER_SIZE] != original[:HEADER_SIZE] or rebuilt[-0x400:] != original[-0x400:]:
        print("Internal error: header or trailing block changed", file=sys.stderr)
        return 5

    total = sum(word for (word,) in struct.iter_unpack("<H", rebuilt[HEADER_SIZE:]))
    if total % 65536 or sha256(rebuilt) != EXPECTED_VSB:
        print("Unexpected revision 2 container", file=sys.stderr)
        return 6
    output_path.write_bytes(rebuilt)
    print(f"Wrote {len(rebuilt)} bytes to {output_path}")
    print(f"SHA-256: {sha256(rebuilt)}")
    print("The updater/bootloader acceptance of this experimental file is unverified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
