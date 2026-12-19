"""Global read, staging, write and PC dispatch on actual ARM code."""
from test_remote import *
from test4 import UC_ARM_REG_R3
defaults=bytes.fromhex('030106000000000101000000000101')
def seed():
    sim.flash[:4096]=b'GLOB'+defaults+b'\xff'*9+b'GLED'+b'\xff'*4064
    m.mem_write(0x240001b8,bytes(sim.flash[:32]))
def start():
    select(0)
    assert q(40)==9 and q(85)==0
    return bytes(q(44+i) for i in range(17))
def stage(a):
    assert q(41)==8
    for v in a:send(106,v)
if __name__=='__main__':
    seed()
    a=start()
    assert a==defaults+b'\x01\0',a
    stage(a[:-1])
    assert q(42) is None
    start();stage([8]+list(a[1:]));assert q(42) is None
    start();v=bytearray(a);v[11]=15;v[16]=1
    stage(v);sim.flash[512]=1
    assert q(42)==9 and q(85)==2
    sim.flash[512]=255
    start();stage(v)
    assert q(42)==9 and q(85)==0 and start()==v
    assert b.r(0x240001c7)==0
    m.mem_write(0x240001b8,bytes(sim.flash[:32]))
    def dispatch(code,n,end=0x4820):
        m.mem_write(0x24020000,bytes([code,n,0]))
        m.reg_write(UC_ARM_REG_R0,0x24020000)
        m.reg_write(UC_ARM_REG_R3,code)
        m.reg_write(UC_ARM_REG_SP,SP)
        m.emu_start(0x4875,end,count=500)
        assert m.reg_read(UC_ARM_REG_PC)==end
    dispatch(176,0,0x4878)
    dispatch(192,32);assert not b.r(job)
    b.w(0x240001b8+27,2);dispatch(192,9);assert not b.r(job)
    b.w(0x240001b8+27,3);dispatch(192,9);assert b.r(job)==71
    b.w(p+0x121,11)
    b.call('work55')
    assert not b.r(job) and not b.answers and b.r(p+0x121)!=11
    sim.run(0,9)
    assert [x[:2] for x in b.answers]==[bytes([207,9])]*2
    print('PASS globals, malformed transfer, sector guard, unchanged live channel, PC routing, no echo')
