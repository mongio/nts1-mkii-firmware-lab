"""Offline firmware regression. USB boundary is mocked, no real device required."""
import sys
from pathlib import Path
from build import build, move, BASE, sha
from test_arp import Board, A, G, ST, UC_HOOK_CODE, UC_ARM_REG_R0, UC_ARM_REG_PC, UC_ARM_REG_LR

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
    b.answers=[];b.packets=[]
    def rx(m,pc,size,user):
        packet=bytes(m.mem_read(m.reg_read(UC_ARM_REG_R0),m.reg_read(UC_ARM_REG_R0+1)))
        b.packets.append(packet)
        if packet[0]==240:
            assert len(packet)==11 and packet[:6]==bytes([240,125,77,84,88,65]) and packet[-1]==247
            ch,id,v,c=packet[6:10];assert c==65^ch^id^v
            packet=bytes([176+ch,111,id,176+ch,112,v])
        b.answers.append(packet)
        m.reg_write(UC_ARM_REG_PC,m.reg_read(UC_ARM_REG_LR))
    b.m.hook_add(UC_HOOK_CODE,rx,begin=0x5a9c,end=0x5a9c)
    return b

def transport(img,sym,rhythm):
    b=board(img,sym)
    b.call('stop4')
    b.m.mem_write(0x2400f6e0,bytes([1,60,96,50])*8)
    def midi(m,pc,size,user):
     messages.append(m.reg_read(UC_ARM_REG_R0))
     m.reg_write(UC_ARM_REG_PC,m.reg_read(UC_ARM_REG_LR))
    for a in [0x3bb94,0x1a088,0x1a0e0]:
     b.m.hook_add(UC_HOOK_CODE,midi if a==0x3bb94 else b.mock,begin=BASE+a,end=BASE+a)
    b.w(0x2400f71a,100)

    messages=[]
    if rhythm:
     b.w(ST-2,12);b.w(ST-1,3)
    for t,playing in [(300,1),(600,0),(900,1)]:
     b.key(7,1);b.key(7,0);b.timer(t)
     assert b.r(0x2400f725)==playing
     b.events.clear()
     for i in range(180):b.call('seq_tick',0,0)
     assert any(e[0]=='synth' for e in b.events)==bool(playing)
    assert messages==[250,252,250]
    b.key(7,1);b.enc(-1);b.key(7,0)
    assert b.events[-1]==('display',b'SEq1')
    b.cc(105,78)
    assert b.answers.pop()[-1]==4
    b.enc(1)
    assert b.events[-1][1].startswith(b'REVERSE')
    b.pot(1,9000)
    assert b.events[-1][1]==b'S 55'
    b.pot(2,12000)
    assert b.events[-1][1]==b'163.0'
    b.key(7,1);b.key(7,0);b.timer(1200)
    assert b.r(ST-8)&7==0 and b.r(0x2400f725)==1
    for _ in range(2):
     b.key(7,1);b.key(7,0)
    assert b.r(ST-8)&7==3
    b.key(7,1);b.key(7,0);b.timer(1500)
    assert b.r(0x2400f725)==1 and messages==[250,252,250]

def run(img,sym):
    for enabled in (False,True):transport(img,sym,enabled)
    b=board(img,sym)
    for t,name in list(zip((1,350,540,730,920,1110,1300),[b'MTXT',b'TXT-',b'XT-1',b'T-1 ',b'-1  ',b'1   ',b'r6.5'])):
        b.timer(t)
        assert b.events[-1]==('display',name)
    for i,(state,name) in enumerate([(2,b'LATC'),(3,b'ADD '),(1,b'ON  ')]):
        b.key(6,1)
        b.timer(1750+1450*i)
        b.timer(2400+1450*i)
        assert b.events[-1]==('display',name)
        assert b.r(G+6)+b.r(ST+27)==state
        b.key(6,0)
        assert b.r(G+6)+b.r(ST+27)==state
        if i==0:
            b.timer(2650); assert b.events[-1]==('display',b'ATCH')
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
    assert b.answers.pop()==bytes([176,111,77,176,112,65])
    b.cc(104,65);b.cc(106,64)
    assert b.r(0x2400f6e1)==0
    click();click()
    assert b.r(ST-8)==2
    b.pot(1,16383);b.pot(2,16383)
    assert b.r(ST-4)==25 and b.r(ST-3)==3
    for i in range(8):
        for j,x in [(1,60+i),(2,99),(3,80),(0,1+i%2)]:
            f=4*i+j
            b.sx(48+f,x);b.cc(105,f)
            assert b.answers.pop()==bytes([176,111,f,176,112,x])
            assert b.r(0x200043b0+f)==x
    click();click();b.timer(4900)
    assert not b.r(G+6)
    for mode in [0,1,2,4]:
        for swing in [0,8,25]:
            for factor in range(1,5):
                b=board(img,sym);b.enter(6,0,4);b.note(60)
                b.w(ST-4,swing+32*mode);b.w(ST-3,factor-1)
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
    from unicorn.arm_const import UC_ARM_REG_C1_C0_2,UC_ARM_REG_FPEXC
    for mode in [0,1,2,4,5]:
        b=board(img,sym)
        b.call('stop4')
        b.m.reg_write(UC_ARM_REG_C1_C0_2,0xf00000)
        b.m.reg_write(UC_ARM_REG_FPEXC,0x40000000)
        b.m.mem_map(0xe0001000,4096)
        for _ in range(2):
            b.key(7,1);b.key(7,0)
        assert b.r(ST-8)&3==3
        q=0x2400f700
        for i in range(8):
            b.m.mem_write(q-32+4*i,bytes([2 if i==3 else 1,60+i,96,50]))
        b.w(q+36,1);b.w(q+8,17);b.w(q+26,100)
        for field,v in [(35,25),(37,mode),(36,100 if mode==5 else 2)]:
            b.sx(48+field,v);b.cc(105,field)
            assert b.answers.pop()[-1]==v
        notes=[]
        for t in range(576):
            i=len(b.events)
            b.call('seq_tick',0,0)
            notes.extend((t,e[1]) for e in b.events[i:] if e[0]=='synth')
        expected=[]
        for n in range(8):
            if n==3:continue
            k=2 if mode==5 else 3 if mode==0 or mode==1 and n%2 or mode==2 and not n%2 or mode==4 and n==7 else 1
            expected.extend((n//2*144+108*(n%2)+j*(36 if n%2 else 108)//k,60+n) for j in range(k))
        assert notes==expected,(notes,expected)
    for pct in [0,100]:
        from test_arp import SP
        result=set()
        for i in range(128):
            b.m.mem_write(SP,i.to_bytes(4,'little'))
            result.add(b.call('choose',5,pct,0,0))
        assert result==({1} if not pct else {2,3,4})
    print('PASS: transport, SEQ1, SEQ/HUMN, startup, latch, both pages, CC, 8 steps, 48 rhythm cases',sha(img))

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    img,sym=build(Path(sys.argv[1]).read_bytes())
    if len(sys.argv)>2:assert img==Path(sys.argv[2]).read_bytes()
    run(img,sym)
