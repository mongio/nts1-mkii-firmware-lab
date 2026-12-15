#!/usr/bin/env python3
"""Apply the NTS-1 mkII 1.3 UP2/RIP IPS delta to a user-provided raw flash image."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import sys


BASE_SHA256 = "b63df176d3dc739e0e24aa66dcbe77a2edceec1d0cc4d02b3e2035dd6e9e3bbd"
PATCHED_SHA256 = "6b64aebfd0f7b700e8ec6abf505070220d55a811e18633726ac572c81be43708"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def apply_ips(source: bytes, patch: bytes) -> bytes:
    if not patch.startswith(b"PATCH"):
        raise ValueError("Not an IPS patch (missing PATCH header)")
    result = bytearray(source)
    pos = 5
    while True:
        if pos + 3 > len(patch):
            raise ValueError("Truncated IPS patch")
        if patch[pos : pos + 3] == b"EOF":
            pos += 3
            if pos == len(patch):
                break
            if pos + 3 != len(patch):
                raise ValueError("Unexpected bytes after IPS EOF")
            new_size = int.from_bytes(patch[pos : pos + 3], "big")
            if new_size < len(result):
                del result[new_size:]
            elif new_size > len(result):
                result.extend(b"\x00" * (new_size - len(result)))
            break

        offset = int.from_bytes(patch[pos : pos + 3], "big")
        pos += 3
        if pos + 2 > len(patch):
            raise ValueError("Truncated IPS record")
        size = int.from_bytes(patch[pos : pos + 2], "big")
        pos += 2
        if size:
            if pos + size > len(patch):
                raise ValueError("Truncated IPS record payload")
            payload = patch[pos : pos + size]
            pos += size
        else:
            if pos + 3 > len(patch):
                raise ValueError("Truncated IPS RLE record")
            rle_size = int.from_bytes(patch[pos : pos + 2], "big")
            value = patch[pos + 2]
            pos += 3
            payload = bytes([value]) * rle_size

        end = offset + len(payload)
        if end > len(result):
            raise ValueError(f"Patch record at 0x{offset:x} exceeds the source image")
        result[offset:end] = payload
    return bytes(result)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path, help="raw NTS-1 mkII 1.3 flash image")
    parser.add_argument("output", type=Path, help="path for the patched raw image")
    parser.add_argument("patch", type=Path, help="IPS patch file")
    args = parser.parse_args()

    original = args.original.read_bytes()
    actual_base = sha256(original)
    if actual_base != BASE_SHA256:
        print(f"Base image SHA-256 mismatch: {actual_base}", file=sys.stderr)
        print(f"Expected: {BASE_SHA256}", file=sys.stderr)
        return 2

    patched = apply_ips(original, args.patch.read_bytes())
    actual_patched = sha256(patched)
    if actual_patched != PATCHED_SHA256:
        print(f"Patched image SHA-256 mismatch: {actual_patched}", file=sys.stderr)
        print(f"Expected: {PATCHED_SHA256}", file=sys.stderr)
        return 3

    args.output.write_bytes(patched)
    print(f"Wrote {len(patched)} bytes to {args.output}")
    print(f"SHA-256: {actual_patched}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
