"""Offline v5 regression. USB boundary is mocked, no real device required."""
import sys
from pathlib import Path
from build5 import build, move, BASE, sha
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'rev4/src'))
from test4 import Board, A, G, ST, UC_HOOK_CODE, UC_ARM_REG_R0, UC_ARM_REG_PC, UC_ARM_REG_LR

def board(img,sym):
    b=Board(img,sym)
    b.w(0x24000187,1)
    b.m.mem_write(0x24001988+12,(0x24030000).to_bytes(4,'little'))
    b.key=lambda k,x:b.call(BASE+move(0x17ebc),0,k,x)
    b.enc=lambda x:b.call(BASE+move(0x18318),0,0,x)
    b.pot=lambda k,x:b.call(BASE+move(0x18554),0,k,x)
    def timer(t):
        b.m.mem_write(0x24030000+36,(t*1000).to_bytes(4,'little'))
        b.call(BASE+move(0x17bb0))
    b.timer=timer
    b.answers=[]
    def rx(m,pc,size,user):
        b.answers.append(bytes(m.mem_read(m.reg_read(UC_ARM_REG_R0),6)))
        m.reg_write(UC_ARM_REG_PC,m.reg_read(UC_ARM_REG_LR))
    b.m.hook_add(UC_HOOK_CODE,rx,begin=0x5a9c,end=0x5a9c)
    return b

def run(img,sym):
    b=board(img,sym)
    for t,name in [(1,b'MTXT'),(650,b'-  1'),(1300,b'r5.1')]:
        b.timer(t)
        assert b.events[-1]==('display',name)
    for i,(state,name) in enumerate([(2,b'HOLD'),(3,b'ADD '),(1,b'ON  ')]):
        b.key(6,1)
        b.timer(1750+1100*i)
        b.timer(2400+1100*i)
        assert b.events[-1]==('display',name)
        assert b.r(G+6)+b.r(ST+27)==state
        b.key(6,0)
        assert b.r(G+6)+b.r(ST+27)==state
    b.key(6,1);b.enc(-1);b.key(6,0)
    assert b.r(ST-8)==1
    for mode in [12,6,18,24,0]:
        b.key(0,1);b.key(0,0)
        assert b.r(ST+26)==mode
    b.pot(1,14500)
    assert b.r(A+2)==22
    def click():
        b.key(6,1);b.key(6,0)
    click()
    assert b.r(ST-8)==0 and b.r(G+6)==1
    b.cc(105,77)
    assert b.answers.pop()==bytes([176,111,77,176,112,51])
    b.cc(104,65);b.cc(106,64)
    assert b.r(0x2400f6e1)==0
    click();click()
    assert b.r(ST-8)==2
    b.pot(1,16383);b.pot(2,16383)
    assert b.r(ST-7)==25 and b.r(ST-6)==3
    for i in range(8):
        for j,x in [(1,60+i),(2,99),(3,80),(0,1+i%2)]:
            f=4*i+j
            b.cc(104,64+f);b.cc(106,x);b.cc(105,f)
            assert b.answers.pop()==bytes([176,111,f,176,112,x])
            assert b.r(0x200043b0+f)==x
    click();click();b.timer(4900)
    assert not b.r(G+6)
    for mode in [0,1,2,4]:
        for swing in [0,8,25]:
            for factor in range(1,5):
                b=board(img,sym);b.enter(6,0,4);b.note(60)
                b.w(ST-7,swing);b.w(ST-6,factor-1);b.w(ST-5,mode)
                got=[(i,o[0]) for i in range(288) if (o:=b.ticks(1))]
                expected=[];start=0
                for n in range(4):
                    length=72+(-1)**n*((72*swing+25)//50)
                    hits=factor if [True,n%2,1-n%2,False,n==3][mode] else 1
                    expected.extend((start+j*length//hits,60+n) for j in range(hits))
                    start+=length
                assert got==expected,(mode,swing,factor,got)
                b.call('stop4')
                assert [e[1] for e in b.events if e[0]=='on']==[e[1] for e in b.events if e[0]=='off']
    print('PASS: startup, latch, both pages, CC, 8 steps, 48 rhythm cases',sha(img))

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    img,sym=build(Path(sys.argv[1]).read_bytes())
    if len(sys.argv)>2:assert img==Path(sys.argv[2]).read_bytes()
    run(img,sym)
