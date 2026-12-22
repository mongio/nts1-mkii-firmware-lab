"""Execute the built VSB as Thumb-2. No device or USB. Mock boundaries listed below."""
from build import BASE, move, build, sha, Path, sys
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_MODE_MCLASS, UC_HOOK_CODE
from unicorn.arm_const import *
A=0x2400f540
ST=A+68
G=0x2400f5a4
END=BASE+0x7f000
SP=0x2001f000
IT=0x47d88
def u32(x):return int.from_bytes(x,'little')
class Board:
 def __init__(self,img,syms):
    self.syms=syms
    m=self.m=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS)
    m.ctl_set_cpu_model(UC_CPU_ARM_CORTEX_M7)
    for start,size in [(BASE,0x80000),(0,0x10000),(0x24000000,0x80000),(0x20000000,0x20000),(0x58020000,0x10000)]:
        m.mem_map(start,size)
    m.mem_write(BASE,img[256:])
    m.mem_write(0x4000,img[256+IT+0x4000:256+IT+0x4000+0x10000-0x4000])
    self.events=[]
    self.w(0x240001b8+12,1);self.w(0x240001b8+17,1)
    m.mem_write(0x24001e10+44,(0x60000).to_bytes(4,'little'))
    for addr in [0x1ce68,0x3bca4,0x1a06c,0x3bb0c,0x3bde4,0x3bd2c,0x3bd4c,
                 0x3bd94,0x3bb4c,0x3bcac,0x1959c,0x1a1f0,0x18e74,0x12144,0x35824]:
        m.hook_add(UC_HOOK_CODE,self.mock,begin=BASE+addr,end=BASE+addr)
    self.call('init4')
    self.call('control4',1)
 def mock(self,m,pc,size,ref):
    a=pc-BASE
    x,y,z=[m.reg_read(UC_ARM_REG_R0+i) for i in range(3)]
    result=0
    if a==0x1ce68:
        m.reg_write(UC_ARM_REG_PC,BASE+0x1c7ed)
        return
    if a==0x35824:
        if z:m.mem_write(x,bytes(m.mem_read(y,z)))
        result=x
    elif a==0x3bca4:result=3
    elif a==0x12144:result=173
    elif a==0x1959c:self.events.append(('display',bytes(m.mem_read(x,y))))
    elif a in [0x3bb0c,0x3bd2c,0x3bd4c,0x3bde4]:
        self.events.append(({0x3bb0c:'synth',0x3bd2c:'on',0x3bd4c:'off',0x3bde4:'end'}[a],x,y,z))
    m.reg_write(UC_ARM_REG_R0,result)
    m.reg_write(UC_ARM_REG_PC,m.reg_read(UC_ARM_REG_LR))
 def w(self,a,v):self.m.mem_write(a,bytes([v]))
 def r(self,a):return self.m.mem_read(a,1)[0]
 def call(self,fn,*args):
    m=self.m
    p=BASE+self.syms[fn] if isinstance(fn,str) else fn
    for i,x in enumerate(args):m.reg_write(UC_ARM_REG_R0+i,x)
    m.reg_write(UC_ARM_REG_SP,SP)
    m.reg_write(UC_ARM_REG_LR,END+1)
    try:m.emu_start(p|1,END,count=200000)
    except Exception:
        print('ERROR',fn,args,hex(m.reg_read(UC_ARM_REG_PC)),hex(m.reg_read(UC_ARM_REG_LR)))
        raise
    assert m.reg_read(UC_ARM_REG_PC)==END and m.reg_read(UC_ARM_REG_SP)==SP,(fn,args)
    return m.reg_read(UC_ARM_REG_R0)
 def rawcc(self,n,v):self.call(0x4e304-IT,0,0,n,v)
 def wire(self,msg):
    self.w(0x20004000,3)
    for x in msg:self.call(0x4c394-IT,1,x)
 def cc(self,n,v):
    # Test operation IDs from 6.4 fixtures. Never send these as CC in 6.5.
    ops=[104,105,106,111,112,80,81,85]
    if n not in ops:return self.rawcc(n,v)
    op=ops.index(n)
    self.sx(op,v)
 def sx(self,op,v):
    self.wire([240,125,77,84,88,1,0,op,v,1^op^v,247])
 def ticks(self,num):
    start=len(self.events)
    for i in range(num):self.call(BASE+move(0x1c878),0)
    return [e[1] for e in self.events[start:] if e[0]=='synth']
 def direct(self,pos):
    self.call('play4',pos,60,98)
    assert self.events[-1][0]=='on',self.events[-4:]
    return self.events[-1][1]
 def enter(self,mode=18,pattern=0,length=6):
    self.call('scale4',mode,0)
    self.call(BASE+move(0x1d2a4),pattern,0)
    self.w(A+2,length)
 def note(self,n):self.call(0x54870-IT,n,93)
 def off(self,n):self.call(0x54770-IT,n)
def test(raw):
 image,sym=build(raw)
 def board():return Board(image,sym)
 b=board()
 for cc,count,addr in [(117,12,A+11),(118,24,ST+26),(85,4,G+6)]:
    for v in range(128):
        b.cc(cc,v)
        got=b.r(addr)
        if cc==85 and got==2:got+=b.r(ST+27)
        assert got==min(v//(128//count),count-1),(cc,v,got)
 print('OK 256 incoming CC + 128 SysEx values through Korg ITCM and dispatch')
 for key in range(6):
    b.call('scale4',key,0)
    for expected in [12+key,6+key,18+key,*([24] if not key else []),key]:
        b.call('panel',0x2500,key,0,1)
        assert b.r(ST+26)==expected and b.events[-1][0]=='display'
 print('OK 25 panel choices')
 b=board()
 limits=[0,6,11,16,22,27,32,38,43,48,54,59,64,70,76,81,86,92,97,102,108,113,118,124]
 for v in range(128):
    b.cc(119,v)
    assert b.r(A+2)==sum(x<=v for x in limits)
 b=board()
 b.w(0x24000187,1)
 p=BASE+move(0x17ebc)
 b.call(p,0,6,1)
 for expected in [12,6,18,24,0]:
    b.call(p,0,0,1)
    b.call(p,0,0,0)
    assert b.r(ST+26)==expected
 b.call(p,0,6,0)
 assert b.r(G+6)==1
 b.m.mem_write(0x24001988+12,(0x24030000).to_bytes(4,'little'))
 for i,expected in enumerate([2,3,1]*2):
    b.call(p,0,6,1)
    for t in ([405000,1100000] if i<3 else [1100000]):
        b.m.mem_write(0x24030000+36,(i*1100000+t).to_bytes(4,'little'))
        b.call(BASE+move(0x17bb0))
    b.call(p,0,6,0)
    assert b.r(G+6)+b.r(ST+27)==expected
 print('OK CC119, button events and sustained ARP with two timer cadences')
 b=board();b.enter()
 b.call('key_on',60,96);b.note(69);b.note(63)
 assert [b.direct(i) for i in range(6)]==[60,63,69,72,75,81]
 b.off(69);b.call('scale4',13,0);b.note(64)
 assert [b.direct(i) for i in range(4)]==[60,64,72,76]
 b.off(63)
 assert b.direct(1)==64
 b.call('key_off',60)
 assert b.r(ST+25)==60 and b.direct(0)==64
 b.off(64)
 b.note(61)
 assert b.r(ST+25)==61
 b.call('cycle4',1);b.off(61)
 assert b.direct(0)==61
 b.note(64);b.note(68);b.off(64);b.off(68)
 assert [b.direct(i) for i in range(2)]==[64,68]
 b.call('cycle4',0);b.note(64);b.off(64)
 assert b.direct(0)==68 and b.r(ST+25)==64
 b.note(68);b.off(68)
 assert not b.r(ST+24) and not b.r(ST+28)
 b.note(72);b.off(72);assert b.direct(0)==72
 b.call('cycle4',0)
 assert b.r(G+6)==1 and not b.r(ST+24)
 for note in range(50):b.note(note)
 assert b.r(G+7)==24 and b.r(ST+24)==24 and b.r(ST+26)==13
 b.call('panic4')
 assert not b.r(ST+24) and not b.r(G+7)
 print('OK touch, MIDI, collision, tonic, LATCH, ADD, capacity, panic')
 for mode in range(12):
    b=board();b.enter(18,mode,6)
    for n in (60,63,69):b.note(n)
    out=b.ticks(72*12)
    tx=[e[1] for e in b.events if e[0]=='on']
    off=[e[1] for e in b.events if e[0]=='off']
    exp=[60,63,69,72,75,81]
    assert len(out)==12 and tx==off==out and set(out)<=set(exp),(mode,out,tx,off)
    if mode==0:assert out==exp*2
    if mode==1:assert out==exp[::-1]*2
    if mode==10:assert out==exp[::2]*4
    if mode==11:assert out==[60,60,63,63,69,69,72,72,75,75,81,81]
 print('OK real tick loop, 12 patterns x 12 events, matching MIDI on/off')
 for cc,control,size in ((117,36,12),(118,37,24)):
    b=board()
    for i in range(size):
        m=b.m
        m.reg_write(UC_ARM_REG_R0,control*256)
        m.reg_write(UC_ARM_REG_R1,i)
        m.reg_write(UC_ARM_REG_R2,3)
        m.reg_write(UC_ARM_REG_SP,SP)
        m.emu_start((0x4d894-IT)|1,0x4da2e-IT,count=500)
        v=m.reg_read(UC_ARM_REG_R6)
        assert m.reg_read(UC_ARM_REG_PC)==0x4da2e-IT and min(v//(128//size),size-1)==i
 print('OK 36 reverse MIDI conversions before transmission')
 # Scale arithmetic checked against an independent nearest-note search.
 intervals=[[0],[0,4,7],[0,5,7],[0,4,8],[0,3,7],[0,3,6],
     list(range(12)),[0,2,4,7,9],[0,2,3,5,7,9,10],[0,2,4,6,8,10],[0,3,5,7,10],[0,2,3,7,9]]
 for scale,steps in enumerate(intervals):
    b=board();b.enter(scale);b.note(60)
    for i in range(24):
        assert b.direct(i)==60+steps[i%len(steps)]+12*((i//len(steps))%4)
    for root in [0,60,127]:
        valid=[x for x in range(128) if (x-root)%12 in steps]
        b.enter(scale+12)
        b.w(ST+25,root)
        for k in range(128):
            b.w(ST,k)
            assert b.direct(0)==min(valid,key=lambda x:(abs(x-k),-x)),(scale,root,k)
 print('OK 288 ONE positions and 4608 FREE quantizations including edges and ties')
 for mode in range(12):
    b=board()
    for length in range(1,25):
        b.call('panic4')
        b.call(BASE+0x1c7cd)
        b.enter(6,mode,length)
        b.note(60)
        # Force the gate counter to a step boundary, leave pitch, parity
        # and direction to the original dispatch and patched Thumb code.
        for j in range(2*length):
            if j:b.w(A+6,0)
            out=b.ticks(1)
            assert len(out)==1 and 60<=out[0]<60+length,(mode,length,j,out)
            if mode in [0,1,10,11]:
                index={0:j%length,1:length-1-j%length,10:2*j%length,11:j//2}[mode]
                assert out==[60+index],(mode,length,j,out)
 print('OK 7200 step boundaries across all 12 patterns and 24 lengths')
 b=board();b.enter(18);b.note(60);b.ticks(2);b.off(60);b.ticks(90)
 assert [e[0] for e in b.events if e[0] in ('on','off')]==['on','off']
 b.note(60);b.ticks(100);b.call('stop4')
 assert not b.r(ST+28) and not b.r(G+6)
 b.off(60);b.call('key_on',62,96);b.call('key_off',62)
 assert b.events[-1][:2]==('off',62)
 print('OK release, stop and raw MIDI with arpeggiator disabled')
 return image
if __name__=='__main__':
    raw=Path(sys.argv[1]).read_bytes()
    image=test(raw)
    if len(sys.argv)>2:assert image==Path(sys.argv[2]).read_bytes()
    print(sha(image))
