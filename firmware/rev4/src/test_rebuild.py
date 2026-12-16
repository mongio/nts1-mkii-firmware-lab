"""Rebuild from the stock image and run offline regression tests. No USB."""
from pathlib import Path
import sys
import tempfile
from build4 import BASE, build, move, sha
from test4 import Board, A, G, ST
from test_recovered import test_image

EXPECTED = {
    '4':  '92acbc710c2fc5b67f1f46004f87fc5f3d480c3d5303bff6bfef6b93727aea25',
    '4b': '9595e79102a9dd3a7fee48e5f9da99d577f9e6e862c478d33784527a931a0735',
    '4c': '8a2ec6058cd55d897af98133690434804cc2d68b4f8145c55ba9fe5078077699',
}

def panel_test(board, revision):
    board.w(0x24000187, 1)
    board.m.mem_write(0x24001988+12, (0x24030000).to_bytes(4,'little'))
    button = BASE + move(0x17ebc)
    period = 0x2400e294
    for i, (state, label) in enumerate([(2,b'HOLD'),(3,b'ADD '),(1,b'ON  ')]*2):
        before = board.r(G+6) + board.r(ST+27)
        board.call(button,0,6,1)
        for t in ([405000,1100000] if i<3 else [1100000]):
            board.m.mem_write(0x24030000+36, (i*1100000+t).to_bytes(4,'little'))
            board.call(BASE+move(0x17bb0))
            assert board.r(G+6) + board.r(ST+27) == before
        mark = len(board.events)
        board.call(button,0,6,0)
        assert board.r(G+6) + board.r(ST+27) == state
        if revision=='4c':
            displays = [e[1] for e in board.events[mark:] if e[0]=='display']
            assert displays[-1]==label, displays
            if state in (2,3):
                assert int.from_bytes(board.m.mem_read(period,2),'little') == (400 if state==2 else 200)
    # Long ARP with a scale edit must not switch HOLD to ADD.
    board.call('control4',2)
    board.call(button,0,6,1)
    board.m.mem_write(0x24030000+36,(7500000).to_bytes(4,'little'))
    board.call(BASE+move(0x17bb0))
    board.call(button,0,0,1)
    board.call(button,0,0,0)
    board.call(button,0,6,0)
    assert board.r(ST+26)==12 and board.r(G+6)==2 and not board.r(ST+27)

def continuity(board, local):
    board.enter(6,0,6)
    board.note(60)
    board.call('control4',2)
    board.off(60)
    assert board.ticks(100)==[60,61]
    phase = board.r(A+6)
    if local:
        board.call('key_on',66,96)
        board.call('key_off',66)
    else:
        board.note(66)
        board.off(66)
    assert phase and board.r(A+6)==phase
    assert board.ticks(144)==[68,69]
    board.call('control4',3)
    board.note(70)
    board.off(70)
    assert board.r(ST+24)==2
    board.note(70)
    board.off(70)
    assert board.r(ST+24)==1 and board.r(ST)==66

def main(original):
    with tempfile.TemporaryDirectory() as tmp:
        for rev, digest in EXPECTED.items():
            img, sym = build(original, revision=rev)
            assert sha(img)==digest, (rev,sha(img))
            path = Path(tmp)/('v'+rev+'.vsb')
            path.write_bytes(img)
            test_image(path)
            if rev!='4':
                panel_test(Board(img,sym),rev)
                for local in (True,False):
                    continuity(Board(img,sym),local)
            if rev=='4c':
                board=Board(img,sym)
                board.enter(24)
                for n in range(24):
                    board.note(40+n)
                assert [board.call('effective_length',a) for a in (0,1,2,3,4,24)]==[24,24,48,72,96,96]
                assert board.direct(95)==99
            print('PASS',rev,digest)

if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit('Run python test_rebuild.py original.vsb without -O')
    main(Path(sys.argv[1]).read_bytes())
