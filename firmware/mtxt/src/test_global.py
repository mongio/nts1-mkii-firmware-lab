"""PC dispatch and retirement of Global CC jobs on actual ARM code."""
from test_remote import *
from test_arp import UC_ARM_REG_R3
defaults=bytes.fromhex('030106000000000101000000000101')
def seed():
    sim.flash[:4096]=b'GLOB'+defaults+b'\xff'*9+b'GLED'+b'\xff'*4064
    m.mem_write(0x240001b8,bytes(sim.flash[:32]))
if __name__=='__main__':
    seed()
    select(0)
    for n in (40,41,42,44,60):
        assert send(105,n) is None and not b.r(job)
    sim.flash[15]=15
    sim.flash[24:28]=b'MT\x01\x03'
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
    b.w(0x240001b8+27,3);dispatch(192,9);assert not b.r(job)
    b.timer(9000);assert b.r(job)==71
    b.w(p+0x121,11)
    b.call('work55')
    assert not b.r(job) and not b.answers and b.r(p+0x121)!=11
    sim.run(0,9)
    assert [x[:2] for x in b.answers]==[bytes([207,9])]*2
    print('PASS retired Global CC, unchanged live channel, PC routing, no echo')
