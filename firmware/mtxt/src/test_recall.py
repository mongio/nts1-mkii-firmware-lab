"""RAM-only tests. Synthetic records are never sent to a device."""
from test_core import *
from build import STORAGE_TASK
from test_arp import SP,UC_ARM_REG_SP,UC_ARM_REG_R1
img,sym=build(Path(sys.argv[1]).read_bytes())
b=board(img,sym)
m=b.m
def hook(a,cb):
    m.hook_add(UC_HOOK_CODE,cb,begin=BASE+a,end=BASE+a)
p=0x20004290
buf=0x20012000
def word(a,v):m.mem_write(a,v.to_bytes(4,'little'))
word(0x24001424,0x20001000)
word(0x24001e3c,0x61000)
word(0x24001a58,BASE+0x3c174)
events=[]
def service(m,pc,size,user):
    a=pc-BASE
    result=0
    if a==0xbb00:
        if events:
            m.emu_stop()
            return
        result=8
    elif a==0x1ae80:
        assert m.reg_read(UC_ARM_REG_R0)==0
        events.append('autosave')
        result=1
    else:raise AssertionError(hex(a))
    m.reg_write(UC_ARM_REG_R0,result)
    m.reg_write(UC_ARM_REG_PC,m.reg_read(UC_ARM_REG_LR))
for a in [0xbb00,0x1ae80,0x11310,0x1133c,0x11360]:hook(a,service)
m.reg_write(UC_ARM_REG_SP,SP)
m.emu_start(BASE+STORAGE_TASK+1,BASE+0x7f000,count=10000)
assert events==['autosave'] and m.reg_read(UC_ARM_REG_PC)==BASE+0xbb00
for a in [0x19b80,0x16828,0x14988,0x14018,0x1431c,0x14634]:hook(move(a),b.mock)
def dsp(m,pc,size,user):
    if pc!=BASE+0x3bca4:b.mock(m,pc,size,user)
m.hook_add(UC_HOOK_CODE,dsp,begin=BASE+0x3ba00,end=BASE+0x3bfff)
load=BASE+move(0x1b04c)
assert b.call(load,buf,2)==1
for n in (48,60,48):
    m.mem_write(buf,b'PROG')
    word(buf+4,0x10000)
    m.mem_write(buf+500,b'PRED')
    steps=b''.join(bytes([1,n+i,96,50]) for i in range(8))
    m.mem_write(buf+0x120,steps)
    word(p+0x20c,1234)
    b.w(p+0x210,7)
    assert b.call(load,buf,2)==0
    assert b.r(p+0x205)&1
    assert m.mem_read(p+0x20c,5)==bytes([210,4,0,0,7])
    assert m.mem_read(p+0x120,32)==steps
    assert m.mem_read(0x2400f6e0,32)==steps
print('PASS autosave dispatch, invalid PROG rejected, A/B/A recall, live steps and cursor')
