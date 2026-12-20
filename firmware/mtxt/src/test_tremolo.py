from test_core import *
from test_core import Board,BASE,ST,UC_HOOK_CODE,UC_ARM_REG_R0
mock=Board.mock
def native(self,m,pc,size,user):
    if pc!=BASE+0x1a1f0:mock(self,m,pc,size,user)
Board.mock=native
img,sym=build(Path(sys.argv[1]).read_bytes())
# Keep the real mode stack and observe the native parameter dispatcher.
for delay in (50,820,2300):
    b=board(img,sym)
    b.m.mem_map(0xc0000000,0x1000000)
    ids=[]
    def trace(m,pc,size,user):
        ids.append(m.reg_read(UC_ARM_REG_R0)>>8)
    b.m.hook_add(UC_HOOK_CODE,trace,begin=BASE+0x59e74,end=BASE+0x59e74)
    for t in (1,350,540,730,920,1110,1300):b.timer(t)
    b.call('stop4')
    b.key(2,1);b.key(2,0);b.enc(1)
    assert b.events[-1]==('display',b'AHR ')
    b.key(2,1)
    for t in range(1310,1301+delay,10):b.timer(t)
    if delay>=400:assert b.events[-1][1].startswith(b'TREM')
    ids.clear();b.pot(1,7400);b.pot(2,6100)
    assert ids==[9,10],ids
    b.cc(105,75);assert not b.answers.pop()[-1]&1
    b.enc(-1);b.enc(-1);b.enc(1)
    assert b.events[-1]==('display',b'HOLD')
    b.key(2,0);b.key(2,1)
    assert b.events[-1]==('display',b'AHR ')
    b.enc(-1);assert b.events[-1]==('display',b'OFF ')
    b.key(2,0);b.enc(-1)
    assert b.events[-1]==('display',b'ADSR')
print('PASS Tremolo rate/depth at 50, 820 and 2300 ms, HOLD and envelope preservation')
