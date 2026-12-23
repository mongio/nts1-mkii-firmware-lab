"""CPU guard: real audio-loop call sites, real Korg bypass and oscillator code.
The cycle counter and the DSP bodies are simulated. No real load is measured."""
from test_core import *
from unicorn.arm_const import *
from test_arp import SP,IT
img,sym=build(Path(sys.argv[1]).read_bytes())
BLOCK=550000000//750
MOD,DLY,REV,OSC=0x24010260,0x2400f7fc,0x2400fdc0,0x20004020
def new():
    global b,m,cyc,cost,seen
    b=board(img,sym);m=b.m
    for t in (1,350,540,730,920,1110,1300):b.timer(t)
    b.call('stop4');b.events.clear()
    m.mem_map(0xe0001000,4096)
    cyc=0xffff0000;cost={};seen=[]
    def tick(n):
        global cyc
        cyc=(cyc+n)&0xffffffff
        m.mem_write(0xe0001004,cyc.to_bytes(4,'little'))
    def back():m.reg_write(UC_ARM_REG_PC,m.reg_read(UC_ARM_REG_LR))
    def wait(m,pc,size,user):
        assert m.reg_read(UC_ARM_REG_R0)==0x7f
        tick(5000);m.reg_write(UC_ARM_REG_R0,event);back()
    m.hook_add(UC_HOOK_CODE,wait,begin=BASE+0xbac8,end=BASE+0xbac8)
    def fx(m,pc,size,user):
        seen.append([m.reg_read(UC_ARM_REG_R0+i) for i in range(4)])
        tick(int(cost[seen[-1][0]]));back()
    for a in (0x2a038,0x26090,0x27ed8):m.hook_add(UC_HOOK_CODE,fx,begin=BASE+a,end=BASE+a)
    b.tick=tick
    for o in (MOD,DLY,REV):b.w(o+12,0x11)
    b.w(OSC,6);b.w(OSC+2,1)
def go(at,end,**r):
    m.reg_write(UC_ARM_REG_SP,SP)
    for k,v in r.items():m.reg_write(UC_ARM_REG_R0+int(k[1:]),v)
    m.emu_start(at|1,end,count=4000)
    assert m.reg_read(UC_ARM_REG_PC)==end and m.reg_read(UC_ARM_REG_SP)==SP
def blocks(n,rest,**c):
    """rest = oscillator, filter and envelope. Suspended modules cost nothing."""
    global cost
    cost={MOD:c.get('mod',0),DLY:c.get('dly',0),REV:c.get('rev',0)}
    for _ in range(n):
        b.tick(int(rest) if not b.r(OSC+2)&2 else min(int(rest),50000))
        for obj,at in ((MOD,0xc608),(DLY,0xc5e0),(REV,0xc59c)):
            if b.r(obj+12)&4 or not cost[obj]:continue
            go(at,at+4,r0=obj,r1=0x200044d0,r2=0x200046d0,r3=64)
            assert seen[-1]==[obj,0x200044d0,0x200046d0,64]
        go(0xabe2,0xabe6,r0=0x7f)
        assert m.reg_read(UC_ARM_REG_R0)==event
def ask(i):
    b.sx(1,i);return b.answers.pop()[-1]
state=lambda:[bool(b.r(o+12)&4) for o in (MOD,DLY,REV)]+[bool(b.r(OSC+2)&2)]
event=1
for pct in (20,60,90,96):
    new();blocks(320,BLOCK*pct/100)
    assert abs(ask(76)-pct)<=1 and state()==[False]*4 and ask(72)==0
# One heavy window is a transient, two in a row are an overload.
new();blocks(32,BLOCK*.4)
blocks(32,BLOCK*1.5);blocks(32,BLOCK*.4);assert state()==[False]*4
# Sum of effects: the heaviest one leaves, the rest keeps playing.
new();blocks(200,BLOCK*.4,mod=BLOCK*.1,dly=BLOCK*.2,rev=BLOCK*.45)
assert state()==[False,False,True,False] and ask(76) in (69,70,71)
b.timer(1500);assert ('display',b'CPUr') in b.events
assert ask(72)==8 and ask(72)==0
b.events.clear();b.timer(1600);assert not b.events
# Korg's resume, used by its loader on a new TYPE, clears the suspension.
b.call(BASE+0x25d78,REV,3,0,1)
assert not b.r(REV+12)&4 and not b.r(REV+12)&0x40
# Two effects needed.
new();blocks(400,BLOCK*.5,mod=BLOCK*.5,dly=BLOCK*.6,rev=BLOCK*.1)
assert state()==[True,True,False,False] and ask(72)==6
# Oscillator alone too heavy: effects stay on, only OSC is silenced.
new();blocks(200,BLOCK*2.5,rev=BLOCK*.2)
assert state()==[False,False,False,True] and ask(72)==1
b.timer(1500);assert ('display',b'CPUO') in b.events
# Stock oscillators are never touched.
new();b.w(OSC,2);blocks(200,BLOCK*1.2);assert state()==[False]*4
# Preset load, Global and other events do not advance the window.
new();event=16;blocks(200,1000);assert ask(76)==0;event=1
# The cycle counter wraps inside every run (start 0xffff0000).
# Both causes at once: the oscillator first, then the delay.
new();blocks(65,BLOCK*1.3,dly=BLOCK*3);assert state()==[False,False,False,True]
blocks(64,BLOCK*1.3,dly=BLOCK*3);assert state()==[False,True,False,True]
# Stock render code with suspended modules: effects pass the dry signal,
# the user oscillator outputs silence and is not called.
new();b.call(BASE+0x25cb0,MOD,3,0,1)
m.reg_write(UC_ARM_REG_C1_C0_2,0xf<<20);m.reg_write(UC_ARM_REG_FPEXC,0x40000000)
dry=bytes((i*7+3)&255 for i in range(512))
m.mem_write(0x200044d0,dry);m.mem_write(0x200046d0,bytes(512))
m.reg_write(UC_ARM_REG_S16,0);m.mem_write(SP+0x5c,(0x200044d8).to_bytes(4,'little'))
go(0xbada,0xbbf8,r7=0x200046e0,r8=0x200048e0)
assert bytes(m.mem_read(0x200046d0,512))==dry and not seen
b.w(OSC+2,3);m.mem_write(0x20004ad0,b'\x55'*256);m.mem_write(SP+4,OSC.to_bytes(4,'little'))
go(0xc584,0xb2f0,r1=3,r5=2)
assert bytes(m.mem_read(0x20004ad0,256))==bytes(256) and b.r(OSC+2)==7
print('PASS CPU guard: load reading, transient, sum of effects, heavy oscillator, stock OSC, Korg resume, dry bypass, counter wrap')
