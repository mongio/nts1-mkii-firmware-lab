"""Run both DSP trampolines, including the original bend addition."""
from test_core import *
from unicorn.arm_const import *
from test_arp import SP,IT
img,sym=build(Path(sys.argv[1]).read_bytes())
b=board(img,sym);m=b.m
for t in (1,350,540,730,920,1110,1300):b.timer(t)
b.call('stop4')
b.key(2,1);b.enc(1);b.key(2,0)
assert b.r(ST-8)&7==7 and not b.r(0x24000186)
b.enc(1);b.pot(1,16383);b.pot(2,16383)
assert b.events[-1][1]==b'5000'
b.cc(105,73);assert b.answers.pop()[-1]==5
b.cc(105,74);assert b.answers.pop()[-1]==127
b.key(2,1);b.key(2,0);assert not b.r(ST-8)&7
m.reg_write(UC_ARM_REG_C1_C0_2,0xf<<20)
def block(n,e=0,bend=0):
    m.reg_write(UC_ARM_REG_SP,SP)
    m.mem_write(0x24000862,(n<<8).to_bytes(2,'little'))
    m.mem_write(0x24000875,bytes([e]))
    m.emu_start((0x52f10-IT)|1,0x52f1a-IT,count=60)
    assert m.reg_read(UC_ARM_REG_R2)==n<<8 and m.reg_read(UC_ARM_REG_R3)==e
    m.mem_write(SP+12,(n<<8).to_bytes(4,'little'))
    m.mem_write(0x24000866,(bend&65535).to_bytes(2,'little'))
    m.reg_write(UC_ARM_REG_R0,0x24000790)
    m.emu_start((0x53020-IT)|1,0x5302c-IT,count=400)
    assert m.reg_read(UC_ARM_REG_PC)==0x5302c-IT and m.reg_read(UC_ARM_REG_SP)==SP
    return m.reg_read(UC_ARM_REG_R0)&65535
b.cc(5,0);b.cc(81,0)
assert block(60,1)==60*256
assert [block(72,i==0,-128) for i in range(4)]==[256*n-128 for n in (63,66,69,72)]
b.cc(80,127);block(72,2)
assert block(48,1)==48*256
assert block(60)==51*256
b.cc(65,0);assert block(60)==60*256
b.cc(65,127);b.cc(81,127)
assert 68*256<block(72,1)<72*256
b.cc(5,127)
out=[block(30) for _ in range(3750)]
assert out==sorted(out,reverse=True) and out[-1]==30*256
print('PASS Glide page, both ITCM hooks, signed bend, Auto, curves, retarget and long ramp')
