"""Public CI test. Only the added Thumb code is required. No Korg image."""
from build4 import BASE, START, DEFAULT, compile4, check, sha
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_MODE_MCLASS, UC_HOOK_CODE
from unicorn.arm_const import *
blob, names=compile4(DEFAULT)
digest='826c53b1d5c39db2df5e2cfb1d6feed5a0f1a7d78bca4da90113e05c53b8e22a'
check(sha(blob)==digest, 'Unexpected ARM build '+sha(blob))
cpu=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS)
cpu.ctl_set_cpu_model(UC_CPU_ARM_CORTEX_M7)
for addr,size in ((BASE,0x80000),(0x20000000,0x20000),(0x24000000,0x10000)):
    cpu.mem_map(addr,size)
cpu.mem_write(BASE+START,blob)
events=[]
def mock(m,pc,size,ref):
    if pc==BASE+0x3bd2c:
        events.append(m.reg_read(UC_ARM_REG_R0))
    m.reg_write(UC_ARM_REG_PC,m.reg_read(UC_ARM_REG_LR))
for p in (0x3bb0c,0x3bd2c,0x3bd4c):
    cpu.hook_add(UC_HOOK_CODE,mock,begin=BASE+p,end=BASE+p)
cpu.mem_write(0x2400f5aa,b'\x01')
for mode,expected in [(18,[60,63,69,72,75,81]),(13,[60,64,67,72,76,79]),(6,list(range(60,66)))]:
    events.clear()
    cpu.mem_write(0x2400f584,bytes([60,69,63]+[0]*21+[3,60,mode,0,0,0,0,0]))
    for pos in range(6):
        cpu.reg_write(UC_ARM_REG_SP,0x2001f000)
        cpu.reg_write(UC_ARM_REG_LR,BASE+0x70001)
        for reg,value in enumerate((pos,60,96)):
            cpu.reg_write(UC_ARM_REG_R0+reg,value)
        cpu.emu_start(BASE+names['play4']+1,BASE+0x70000,count=20000)
        check(cpu.reg_read(UC_ARM_REG_PC)==BASE+0x70000,'No return')
    check(events==expected,repr(events))
    print(mode,events)
print(len(blob),'bytes',sha(blob))
