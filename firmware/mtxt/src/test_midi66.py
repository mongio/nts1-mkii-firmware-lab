"""CC121, CC120, RPN bend range, CC1, broadcast query and queued Program Change."""
from test_presets import *
from test_arp import IT
from unicorn.arm_const import *
from test_global import seed
def cc(n,v,port=1):
    b.w(0x20004000,3)
    for x in (176,n,v):b.call(0x4c394-IT,port,x)
def ask(i):
    b.sx(1,i);return b.answers.pop()[-1]
def bend(v):
    b.w(0x20004000,3)
    for x in (224,v&127,v>>7):b.call(0x4c394-IT,1,x)
def pitch(note,n=1):
    """Stock argument set-up, 6.6 hook, stock continuation."""
    out=[]
    for _ in range(n):
        m.reg_write(UC_ARM_REG_SP,SP);m.mem_write(SP+12,(note<<8).to_bytes(4,'little'))
        m.reg_write(UC_ARM_REG_R0,0x24000790)
        m.emu_start((0x53020-IT)|1,0x5302c-IT,count=600)
        r=m.reg_read(UC_ARM_REG_R0);assert r<0x80000000;out.append(r-(note<<8))
    return out if n>1 else out[0]
def fresh():
    init()
    globals().update(b=sim.b,m=sim.m)
    m.reg_write(UC_ARM_REG_C1_C0_2,0xf<<20);m.reg_write(UC_ARM_REG_FPEXC,0x40000000)
    for t in (1,350,540,730,920,1110,1300):b.timer(t)
import test_presets as sim
fresh()
assert pitch(60)==0
bend(16383);assert pitch(60)==512
bend(0);assert pitch(60)==-512
bend(8192);assert pitch(60)==0
def rpn(msb,lsb,v,port=1):cc(101,msb,port);cc(100,lsb,port);cc(6,v,port)
rpn(0,0,12);bend(16383);assert pitch(60)==12*256
bend(0);assert pitch(60)==-12*256 and pitch(5)==-5*256
rpn(0,0,100);assert pitch(60)==-24*256
rpn(0,0,0);assert pitch(60)==0
rpn(0,0,2);assert pitch(60)==-512
rpn(0,1,24);assert pitch(60)==-512                 # another RPN
rpn(127,127,24);assert pitch(60)==-512             # null
cc(101,0);cc(100,0);cc(99,1);cc(98,1);cc(6,24)     # NRPN selected afterwards
assert pitch(60)==-512
assert bytes(m.mem_read(0x24000176,2))==b'\x7f\x7f'
b.w(0x240001c5,1);cc(99,1);cc(98,3);cc(6,24);assert pitch(60)==-512
assert bytes(m.mem_read(0x24000176,2))==bytes([1,3])  # stock NRPN address kept
rpn(0,0,2);assert pitch(60)==-512
assert bytes(m.mem_read(0x24000176,2))==b'\x7f\x7f'
cc(121,0);assert pitch(60)==0
cc(6,24);bend(16383);assert pitch(60)==512         # reset also clears RPN, not range
bend(8192)
print('PASS pitch bend range 0-24, null and other RPN, NRPN isolation, no wrap below note 0')
cc(1,127);w=pitch(60,300);assert 125<=max(w)<=128 and -128<=min(w)<=-125,(max(w),min(w))
turns=sum(x<0<=y for x,y in zip(w,w[1:]));assert turns in (2,3)
cc(1,0);assert set(pitch(60,50))=={0}
cc(1,64);cc(121,0);assert set(pitch(60,50))=={0}
print('PASS CC1 vibrato depth, rate, return to zero')
b.call('stop4')
cc(5,77);cc(65,127);cc(68,127);cc(64,127)
b.note(60);b.off(60);assert ask(75)==3 and b.r(0x2400f5ab)==1
cc(121,0);assert ask(75)==2 and b.r(0x2400f5ab)==0
assert ask(73)==1 and ask(74)==77
cc(64,127);b.note(60);b.off(60);assert b.r(0x2400f5ab)==1
cc(120,0);assert ask(75)==2 and b.r(0x2400f5ab)==0
print('PASS CC121 releases HOLD and keeps Glide, stock CC120 releases HOLD')
b.answers.clear()
def wire(ch,op,v):b.wire([240,125,77,84,88,1,ch,op,v,1^ch^op^v,247])
b.w(0x240001c7,5)
wire(127,1,77);assert b.packets[-1][6:9]==bytes([5,77,66]);b.answers.clear()
for op,v in ((1,75),(7,127),(5,127),(0,119)):wire(127,op,v)
assert not b.answers and not b.r(0x2400f5aa)
b.w(0x240001c7,0)
print('PASS channel discovery, no broadcast writes')
seed()
def pc(n):
    b.w(0x20004000,3)
    for x in (192,n):b.call(0x4c394-IT,1,x)
def tick(t):b.timer(t)
b.w(0x2400f725,1);pc(3);pc(9);tick(2000);assert not b.r(job)
b.w(0x2400f725,0);b.w(0x2400f5ab,1);tick(2100);assert not b.r(job)
b.w(0x2400f5ab,0);tick(2200);assert b.r(job)==71 and b.r(ST+31)==9
b.call('work55');tick(2300);assert not b.r(job);tick(2400);assert not b.r(job)
b.w(0x240001b8+24,ord('M'));b.w(0x240001b8+25,ord('T'));b.w(0x240001b8+26,1);b.w(0x240001b8+27,0)
pc(4);tick(2500);assert not b.r(job)
print('PASS queued Program Change: last one wins, waits for SEQ and notes, honours PC.r')
# Live reads keep the EG double click alive.
b.cc(68,0)
def tap():b.key(2,1);b.key(2,0)
b.timer(5000);tap()
for i in (0,33,75,76,77):b.sx(1,i)
b.answers.clear();b.timer(5080);tap();assert b.events[-1]==('display',b'LEG1')
print('PASS EG double click during live reads')
