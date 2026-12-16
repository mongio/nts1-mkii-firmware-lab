"""Simulate memory only at the Korg read API. Never attach a device."""
from test5 import *
from unicorn.arm_const import UC_ARM_REG_IPSR,UC_ARM_REG_BASEPRI,UC_ARM_REG_PRIMASK
def setup(b):
    log=[]
    flash=bytearray(b'\xff'*0x70000)
    flash[65536:65540]=b'PROG'
    flash[66036:66040]=b'PRED'
    m=b.m
    m.mem_write(0x24001a58,(BASE+0x3c174).to_bytes(4,'little'))
    b.w(0x24001e3d,16)
    def read(m,pc,size,user):
        assert pc==BASE+0x112e4,hex(pc)
        a,p,n=[m.reg_read(UC_ARM_REG_R0+i) for i in range(3)]
        assert (n==4 and 0x10000<=a<0x20000 and a%4096 in (0,500)) or (n==32 and 0x30000<=a<=0x70000-n)
        log.append(a)
        m.mem_write(p,bytes(flash[a:a+n]))
        m.reg_write(UC_ARM_REG_R0,int(a==0x30000 and flash[0]==0))
        m.reg_write(UC_ARM_REG_PC,m.reg_read(UC_ARM_REG_LR))
    for a in [0x112e4,0x11310,0x1133c,0x11360,0x112a4]:
        m.hook_add(UC_HOOK_CODE,read,begin=BASE+a,end=BASE+a)
    return flash,log
if __name__=='__main__':
    img,sym=build(Path(sys.argv[1]).read_bytes())
    b=board(img,sym)
    flash,log=setup(b)
    def query(i):
        b.cc(105,i)
        assert b.answers[-1][2]==i
        return b.answers.pop()[-1]
    from test4 import SP,UC_ARM_REG_SP,UC_ARM_REG_R1
    def wait(m,pc,size,user):
        assert m.reg_read(UC_ARM_REG_R0)==127 and m.reg_read(UC_ARM_REG_R1)==50000
        assert m.reg_read(UC_ARM_REG_LR)==BASE+0x5ef9d
        m.emu_stop()
    b.m.mem_write(0x24001424,(0x20001000).to_bytes(4,'little'))
    b.m.hook_add(UC_HOOK_CODE,wait,begin=BASE+0xbb00,end=BASE+0xbb00)
    def get(i):
        size=len(log)
        assert query(i)==7 and query(105)==7 and query(i)==117
        assert len(log)==size
        b.m.reg_write(UC_ARM_REG_SP,SP)
        b.m.emu_start(BASE+0x5ef81,BASE+0x7f000,count=200000)
        assert b.m.reg_read(UC_ARM_REG_PC)==BASE+0xbb00
        return query(105)
    b.m.reg_write(UC_ARM_REG_PRIMASK,1)
    assert query(104)==7 and not log
    b.m.reg_write(UC_ARM_REG_PRIMASK,0)
    b.call('work55')
    assert query(105)==8
    assert get(104)==8
    flash[65536]=0
    assert get(104)==125
    for reg in [UC_ARM_REG_BASEPRI,UC_ARM_REG_PRIMASK]:
        b.m.reg_write(reg,1)
        assert get(38)==(120 if reg==UC_ARM_REG_BASEPRI else 121)
        b.m.reg_write(reg,0)
    b.w(0x24001e44,1)
    assert get(38)==123
    b.w(0x24001e44,0)
    b.w(0x24001a58,0)
    assert get(38)==122
    b.w(0x24001a58,0x74)
    flash[0]=0
    assert get(38)==124
    flash[0]=255
    log.clear()
    flash[0x30000]=flash[-1]=0
    for i in range(64):
        assert get(i+38+(2 if i>=39 else 0))==(10 if i in (0,63) else 9)
    assert log==list(range(0x30000,0x70000,32))
    print('PASS 8192 bounded reads, boundary bytes, guard and error paths')
