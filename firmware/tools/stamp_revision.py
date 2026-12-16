"""Firmware Lab producer step for a new NTS-1 mkII build based on Korg 1.03.
Run only after linking, with the final 64 bytes of sector 2 reserved.
This utility is separate from the USB installer. No device I/O.
"""
import argparse
import hashlib
from pathlib import Path
import struct

START = 0x60100 - 64
SIZE = 0x80100
PROTECTED = (
    (0, 256, 'd6af74eb23acca9b59531c40804bce3e10d68ffdb3000bf5f3855725c541d02c'),
    (256, 0x20100, '01e69da3b73da6d528e9c5fcc11ec75d827d81f3924829bdbf35f53b0692454c'),
    (0x60100, SIZE, 'f7ba466e90ddd0898a7ce3e21a95db5b28fc3834e071dfda94a60823e5cc9a01'),
)

def checksum(data):
    return sum(struct.unpack_from('<262144H', data, 256)) & 65535

def stamp(data, revision):
    if not 44 <= revision <= 999999:
        raise ValueError('New revision ID must be between 044 and 999999')
    if len(data) != SIZE or checksum(data):
        raise ValueError('Invalid input length or checksum')
    for lo, hi, expected in PROTECTED:
        if hashlib.sha256(data[lo:hi]).hexdigest() != expected:
            raise ValueError('Unexpected header, bootloader or final sector')
    if data[START:START+64] != bytes([255])*64:
        raise ValueError('Reserved revision area already occupied')
    out = bytearray(data)
    struct.pack_into('<8sI18x', out, START, b'NTS1REV1', revision)
    out[START+30:START+62] = hashlib.sha256(out).digest()
    struct.pack_into('<H', out, START+62, 0)
    struct.pack_into('<H', out, START+62, -checksum(out) & 65535)
    if checksum(out):
        raise ValueError('Final checksum invalid')
    return bytes(out)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--revision', type=int, required=True)
    parser.add_argument('--sha256', required=True, help='Expected SHA-256 of unstamped build')
    opts = parser.parse_args()
    base = opts.source.read_bytes()
    if hashlib.sha256(base).hexdigest() != opts.sha256.lower():
        parser.error('Input does not match expected SHA-256')
    result = stamp(base, opts.revision)
    with opts.output.open('xb') as f:
        f.write(result)
    print(f'{opts.revision:03d}  {hashlib.sha256(result).hexdigest()}  {opts.output.name}')
