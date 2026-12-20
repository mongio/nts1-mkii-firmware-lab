"""Integration with ARM/virtual flash from test_presets. No hardware."""
from test_presets import *
import test_presets as sim
from test_arp import UC_ARM_REG_LR,UC_ARM_REG_PC,SP,UC_ARM_REG_SP,END
sim.init()
b=sim.b
m=b.m
for t in (1,350,540,730,920,1110,1300):b.timer(t)
def send(cc,v):
    b.cc(cc,v)
    if b.r(job) in range(65,72):
        m.reg_write(UC_ARM_REG_SP,SP)
        m.reg_write(UC_ARM_REG_LR,END+1)
        m.emu_start(BASE+sym['work55']+1,END,count=2000000)
        assert m.reg_read(UC_ARM_REG_PC)==END
    if b.answers:
        reply=b.answers.pop()
        assert reply[2]==v
        return reply[-1]
def q(i):return send(105,i)
def select(slot):
    for v in [119,120,slot]:send(104,v)
    r=q(87);assert r==slot,(r,slot,b.r(job),b.r(ST+29),bytes(m.mem_read(0x2400e534+2304,20)).hex())
def request(slot,cmd):
    select(slot)
    assert q(cmd)==9
    return q(85)
def read(slot):
    assert request(slot,80)==0
    return [q(90+i%32) for i in range(613)]
def upload(slot,data):
    select(slot)
    assert q(83)==8
    for i,x in enumerate(data):
        send(106,x)
        if i%16==15:assert q(86)==(i+1)%128
    return q(84)
assert q(82)==None
assert q(77)==63
b.w(p+0x121,72)
assert request(9,82)==0
data=read(9)
assert upload(11,data)==9 and q(85)==0
b.w(p+0x121,48)
assert request(11,81)==0 and b.r(p+0x121)==72
writes=len(sim.ops)
assert upload(11,data[:-1])==12
data[300]^=1
assert upload(11,data)==9 and q(85)==5
assert len(sim.ops)==writes
print('PASS MIDI preset save/export/import/load, partial and corrupt restore blocked')
if __name__=='__main__':
    sim.flash[:]=bytes([255])*len(sim.flash)
    for i in range(32):
        b.w(p+0x121,30+i)
        assert request(i,82)==0
    original=[read(i) for i in range(32)]
    sim.flash[:]=bytes([255])*len(sim.flash)
    for i,v in enumerate(original):
        assert upload(i,v)==9 and q(85)==0
        assert read(i)==v
        assert request(i,81)==0 and b.r(p+0x121)==30+i
    print('PASS 32 MIDI preset export, restore, byte comparison and recall')
