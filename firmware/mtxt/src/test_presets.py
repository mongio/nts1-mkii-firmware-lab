"""Execute the built ARM code. All external storage calls target a bytearray."""
from test_core import *
from test_arp import SP,UC_ARM_REG_SP,END
import zlib
img,sym=build(Path(sys.argv[1]).read_bytes())
if __name__=="__main__" and len(sys.argv)>2:assert img==Path(sys.argv[2]).read_bytes()
flash=bytearray(b'\xff'*0x70000)
p=0x20004290
job=ST+30
ops=[]
fault=0
def init():
    global b,m
    b=board(img,sym)
    b.call('stop4')
    m=b.m
    def hook(a,cb):m.hook_add(UC_HOOK_CODE,cb,begin=BASE+a,end=BASE+a)
    def word(a,v):m.mem_write(a,v.to_bytes(4,'little'))
    word(0x24001e3c,0x61000)
    word(0x24001a58,BASE+0x3c174)
    word(p+4,65536)
    m.mem_write(p,b'PROG')
    m.mem_write(p+500,b'PRED')
    def io(m,pc,size,user):
        op=pc-BASE
        a,ptr,n=[m.reg_read(UC_ARM_REG_R0+i) for i in range(3)]
        err=0
        if op==0x112a4:ops.append(('protect',a))
        else:
            if op==0x1133c:a*=4096;n=4096
            assert (0<=a<a+n<=4096) or 0x30000<=a<a+n<=0x70000
            if op==0x112e4:m.mem_write(ptr,bytes(flash[a:a+n]))
            else:
                assert ops[-1][0]!='protect' or ops[-1][1]==0
                ops.append((op,a,n))
                if op==0x1133c:flash[a:a+n]=b'\xff'*n
                else:
                    assert flash[a:a+n]==b'\xff'*n
                    if fault and n==532:err=1;n=fault
                    flash[a:a+n]=m.mem_read(ptr,n)
        m.reg_write(UC_ARM_REG_R0,err)
        m.reg_write(UC_ARM_REG_PC,m.reg_read(UC_ARM_REG_LR))
    for a in [0x112a4,0x11310,0x1133c,0x112e4]:hook(a,io)
    for a in [0x19b80,0x16828,0x14988,0x14018,0x1431c,0x14634,0x199bc]:hook(move(a),b.mock)
    def dsp(m,pc,size,user):
        if pc!=BASE+0x3bca4:b.mock(m,pc,size,user)
    m.hook_add(UC_HOOK_CODE,dsp,begin=BASE+0x3ba00,end=BASE+0x3bfff)
def click(k):
    b.key(k,1);b.key(k,0)
def run(k,slot,result=128):
    click(k);click(k)
    assert b.r(ST-8)&7==5+k,(k,b.r(ST-8),b.r(ST+29))
    for i in range(slot):b.enc(1)
    click(k)
    assert b.r(job)==1+32*k+slot,b.r(job)
    m.reg_write(UC_ARM_REG_SP,SP)
    m.reg_write(UC_ARM_REG_LR,END+1)
    m.emu_start(BASE+sym['work55']+1,END,count=2000000)
    assert m.reg_read(UC_ARM_REG_PC)==END
    assert b.r(job)==result,(k,slot,b.r(job),result)
    b.timer(350)
    assert not b.r(job)
    if result!=128:
        assert b.r(ST-8)&7==5+k and b.r(ST+31)==slot
        click(3)
    assert b.r(ST-8)&7==0
init()
run(0,0,129)
click(1);click(1);b.enc(-1);assert b.events[-1][1]==b'SP32'
click(6);assert not b.r(job) and not ops
for i in range(32):
    b.w(p+0x121,48+i)
    b.w(ST-4,i%26)
    b.w(ST+26,i%25)
    b.cc(68,127*(i%2));b.cc(5,i*4);b.cc(65,127);b.cc(81,127*((i//2)%2))
    run(1,i)
    a=0x30000+i*8192
    assert zlib.crc32(flash[a:a+528])==int.from_bytes(flash[a+528:a+532],'little')
init()
for i in reversed(range(32)):
    run(0,i)
    b.cc(105,75);assert b.answers.pop()[-1]==2*(i%2)
    b.cc(105,74);assert b.answers.pop()[-1]==i*4
    b.cc(105,73);assert b.answers.pop()[-1]==1+4*((i//2)%2)
    assert b.r(p+0x121)==48+i and b.r(ST-4)==i%26
    assert b.r(ST+26)==i%25
for n in [81,82,83]:
    b.w(p+0x121,n);run(1,0)
init()
run(0,0);assert b.r(p+0x121)==83
fault=111
run(1,0,131)
assert ops[-1]==('protect',1)
fault=0
init()
run(0,0);assert b.r(p+0x121)==83
# The damaged twin is recycled. The valid copy is never erased first.
def recycled(value,slot=0):
    ops.clear();b.w(p+0x121,value);run(1,slot)
    erases=[o for o in ops if o[0]==0x1133c]
    assert len(erases)==1
    init();run(0,slot);assert b.r(p+0x121)==value
    return erases[0][1]
one=recycled(84)
b.w(p+0x121,85);run(1,0)                      # both copies valid again
newest=0x30000 if int.from_bytes(flash[0x30008:0x3000c],'little')>int.from_bytes(flash[0x31008:0x3100c],'little') else 0x31000
twin=newest^0x1000
# Power lost during the erase: arbitrary bytes over the whole sector.
flash[twin:twin+4096]=bytes((i*73+11)&255 for i in range(4096))
init();run(0,0);assert b.r(p+0x121)==85
assert recycled(86)==twin
# First save of an empty slot interrupted at every kind of offset.
for slot,cut in ((9,4),(10,111),(11,531)):
    a=0x30000+8192*slot;flash[a:a+8192]=b'\xff'*8192
    fault=cut;b.w(p+0x121,50);run(1,slot,131);fault=0
    init();run(0,slot,133)
    recycled(51,slot)
ops.clear()
# Foreign data in a slot never saved by us, in either sector, head or tail.
a=0x30000+8192*5
for at in (0,3000,4096,4096+3000):
    flash[a:a+8192]=b'\xff'*8192;flash[a+at]=0
    run(1,5,130)
b.w(0x2400f725,1);run(1,7,132)
assert not ops
print('PASS 32 panel slots, restart, overwrite, CRC, partial write fallback, foreign data and playback guards')
# Capture display duration at the same mock boundary as test_arp.
from unicorn.arm_const import UC_ARM_REG_R3
class Panel(Board):
    def mock(self,m,pc,size,user):
        if pc==BASE+0x1959c:self.duration=m.reg_read(UC_ARM_REG_R3)
        super().mock(m,pc,size,user)
import test_core
test_core.Board=Panel
init()
for key,label in [(0,b'LP'),(1,b'SP')]:
    click(key);click(key)
    assert b.events[-1]==('display',label+b'01') and b.duration==0
    b.enc(-1)
    assert b.events[-1]==('display',label+b'32') and b.duration==0
    for t in (1100,3300,15000,60000):b.timer(t)
    assert b.r(ST-8)&7==5+key and b.r(ST+31)==31
    click(3)
    assert b.events[-1]==('display',b'End ') and b.duration==1000
    assert b.r(ST-8)&7==0 and not b.r(job) and not ops
print('PASS LP/SP base display duration, 60s menu state and cancel via MOD')
if __name__=='__main__':
    flash[:]=b'\xff'*len(flash)
    init()
    b.cc(64,127);b.cc(68,127);b.cc(80,127);run(1,0)
    b.cc(64,0);b.cc(68,0);b.cc(65,0);run(0,0)
    b.cc(105,75);assert b.answers.pop()[-1]==2
    b.cc(105,73);assert b.answers.pop()[-1]==2
    # Prior records do not carry the GL extension.
    a=0x30000
    flash[a+520:a+524]=bytes(4)
    flash[a+528:a+532]=zlib.crc32(flash[a:a+528]).to_bytes(4,'little')
    b.cc(64,127);run(0,0)
    b.cc(105,75);assert b.answers.pop()[-1]&1
    b.cc(105,73);assert b.answers.pop()[-1]==0
    assert b.r(ST+27)==0
    print('PASS Auto, live HOLD independent, legacy record defaults')
