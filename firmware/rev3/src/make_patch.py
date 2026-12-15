"""Generate two BPS deltas from a local Korg 1.3 VSB. Python 3.9+."""
import argparse
import struct
import zlib
from pathlib import Path
from build_r3 import build, layout, sha, NAME, ENTRY
ROOT = Path(__file__).resolve().parents[1]

def number(n):
    buf = bytearray()
    while n >= 128:
        buf.append(n & 127)
        n = (n >> 7) - 1
    buf.append(n | 128)
    return bytes(buf)

def crc(data):
    return struct.pack('<I', zlib.crc32(data))

def patch(source, target, header):
    """Reuse the original ranges via SourceCopy. Emit only changes as literals."""
    assert len(source) == len(target)
    out = bytearray(b'BPS1' + number(len(source)) + number(len(target)) + number(0))
    regions = [(header+z, header+z+b-a, a-z) for a,b,z in layout()]
    stream = [(0,regions[0][0],0)] + regions + [(regions[-1][1],len(target),0)]
    source_cursor = 0
    for start, stop, delta in stream:
        pos = start
        while pos < stop:
            length = 1
            same = source[pos+delta] == target[pos]
            while pos+length < stop and (source[pos+length+delta] == target[pos+length]) == same:
                length += 1
            action = (2 if delta else 0) if same else 1
            out += number((length-1)*4 + action)
            if action == 1:
                out.extend(target[pos:pos+length])
            if action == 2:
                distance = pos + delta - source_cursor
                out += number(2*abs(distance) + int(distance < 0))
                source_cursor = pos + delta + length
            pos += length
    out.extend(crc(source) + crc(target))
    out.extend(crc(out))
    return bytes(out)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('vsb', type=Path)
    parser.add_argument('directory',type=Path)
    args = parser.parse_args()
    base = args.vsb.read_bytes()
    target = build(base)
    args.directory.mkdir(exist_ok=True,parents=True)
    for name,part,offset in [('vsb',slice(None),256),('raw',slice(256,-1024),0)]:
        path = args.directory/('NTS1-Rev3-'+name+'.bps')
        data = patch(base[part],target[part],offset)
        with path.open('xb') as f:
            f.write(data)
        print(sha(data),path)
