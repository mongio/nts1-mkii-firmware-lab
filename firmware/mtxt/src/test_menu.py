"""ARM tests of the Global callbacks and relocated native loop."""
import test_presets as sim
from test_presets import *
from build import decode_branch
from test_arp import Board
orig=Board.mock
def setup(self,m,pc,size,user):
    orig(self,m,pc,size,user)
    if pc==BASE+0x3bca4:m.reg_write(UC_ARM_REG_R0,5)
Board.mock=setup
sim.init()
b=sim.b
m=b.m
menu=0x2400e52c
g=0x240001b8
sector=b'GLOB'+bytes.fromhex('030106000000000101000000000101')+bytes([255])*9+b'GLED'
sim.flash[:32]=sector
m.mem_write(g,sector)
for addr in (0x196c8,0x19920,0x19f68,0x20960):
    m.hook_add(UC_HOOK_CODE,b.mock,begin=BASE+addr,end=BASE+addr)
worker=BASE+decode_branch(img[256:],0x248e2)[0]
def turn(d):b.call(BASE+0x20a68,0,0,d)
def knob(v):b.call(BASE+0x20aea,0,2,v)
def show(label):
    b.events.clear()
    assert not b.call(worker)
    assert ('display',label) in b.events,(label,b.events,b.r(menu+2))
def key(k):b.call(BASE+0x1a578,0,k,1)
for n in range(1,15):
    turn(1)
    assert b.r(menu+2)==n
show(b'APO.1')
turn(1);show(b'PC.r1')
knob(0);show(b'PC.r0')
turn(1);show(b'PC.t0')
knob(16383);show(b'PC.t1')
turn(1);show(b'JUMP')
knob(6000);show(b'CtCH')
knob(16000);show(b'Soft')
knob(0);show(b'JUMP')
turn(1);show(b'CAl\0\0')
turn(-1);show(b'JUMP')
turn(-1);show(b'PC.t1')
turn(-1);show(b'PC.r0')
turn(-1);show(b'APO.1')
turn(1);key(5);assert b.call(worker)==1
assert bytes(m.mem_read(g,32))==sector and sim.flash[:32]==sector
turn(15);knob(0);turn(1);knob(8192);turn(1);knob(16000);key(6)
assert b.call(worker)==1
assert sim.flash[:32]==sector[:24]+b'MT\1\x0aGLED'
turn(18);key(6);assert b.r(menu+3)&4 and not b.r(menu+3)&0x30
assert b.call(worker)==0
b.call(BASE+0x1a668)
turn(-1);show(b'APO.1')
m.mem_write(g+24,b'ABCD');turn(1);knob(8192);show(b'LoCK')
assert bytes(m.mem_read(g+24,4))==b'ABCD'
print('PASS panel setup, TYPE/B, cancel, save, calibration selection and unknown flags')
