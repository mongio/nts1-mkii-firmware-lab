"""Run prebuilt VSBs under Unicorn without compiling or opening USB."""
import sys
from pathlib import Path
from test4 import Board, A, G, ST, decode_branch, move

def test_image(path):
    img = path.read_bytes()
    hooks = dict(init4=0x24954, control4=0x1bccc, panel=0x17f88, play4=0x1ca9c)
    symbols = {k: decode_branch(img[256:], move(p))[0] for k,p in hooks.items()}
    for cc, addr in [(117,A+11),(118,ST+26),(85,G+6),(119,A+2)]:
        board = Board(img,symbols)
        limits = [0,6,11,16,22,27,32,38,43,48,54,59,64,70,76,81,86,92,97,102,108,113,118,124]
        for v in range(128):
            board.cc(cc,v)
            got = board.r(addr)
            if cc == 85 and got == 2:
                got += board.r(ST+27)
            expected = {117:min(v//10,11),118:min(v//5,23),85:v//32,
                        119:sum(t<=v for t in limits)}[cc]
            assert got==expected,(cc,v,got,expected)
    board = Board(img,symbols)
    board.cc(118,0)
    for expected in [12,6,18,24 if path.stem=='v4c' else 0]:
        board.call('panel',0x2500,0,0,1)
        assert board.r(ST+26)==expected
    if path.stem=='v4c':
        assert board.events[-1]==('display',b'KEYS')
        for length in range(1,5):
            board = Board(img,symbols)
            board.cc(118,0)
            for _ in range(4):
                board.call('panel',0x2500,0,0,1)
            board.cc(117,0)
            board.cc(119,limits[length-1])
            for n in (60,67,64):
                board.note(n)
            cycle = [n+12*i for i in range(length) for n in (60,64,67)]
            assert board.ticks(72*13)==(cycle*5)[:13],length
    print(path.name,'OK')

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Run without -O')
    for name in ('v4','v4b','v4c'):
        test_image(Path(sys.argv[1])/(name+'.vsb'))
