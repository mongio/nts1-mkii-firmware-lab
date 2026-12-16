"""Offline-only. Run with the v5.5 DIAG VSB. No USB or physical writes."""
import hashlib, sys, struct
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'rev4/src'))
from test4 import Board, BASE, Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_MODE_MCLASS, UC_HOOK_CODE, UC_ARM_REG_R0, UC_ARM_REG_PC, UC_ARM_REG_LR
image=Path(sys.argv[1]).read_bytes()
assert __debug__ and hashlib.sha256(image).hexdigest()=='6e044ecaaa7c319894975addb1189c0dedd4642d75492f81fab409db2498db29'
b=Board.__new__(Board)
m=b.m=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS)
for start,size in [(BASE,0x80000),(0x20000000,0x20000),(0x24000000,0x80000)]:
    m.mem_map(start,size)
m.mem_write(BASE,image[256:])
def word(p,x):m.mem_write(p,struct.pack('<I',x))
word(0x24001a58,BASE+0x3c174)
word(0x24001e10+44,0x61000)
lo=b.call(BASE+0x10a0c)
stride=b.call(BASE+0x10a20)
assert (lo,stride)==(65536,4096)
flash=bytearray(b'\xff'*stride*16)
writes=[]
def io(m,pc,size,user):
    a=pc-BASE
    x,y,z=[m.reg_read(UC_ARM_REG_R0+i) for i in range(3)]
    result=0
    if a==0x1c790:result=1
    if a==0x1133c:
        i=x*4096-lo
        assert 0<=i<=len(flash)-4096
        flash[i:i+4096]=b'\xff'*4096
        writes.append(('erase',i))
    if a in (0x112e4,0x11310):
        i=x-lo
        assert 0<=i<=len(flash)-z
        if a==0x112e4:m.mem_write(y,bytes(flash[i:i+z]))
        else:
            assert z==512 and flash[i:i+z]==b'\xff'*z
            flash[i:i+z]=m.mem_read(y,z)
            writes.append(('write',i))
    m.reg_write(UC_ARM_REG_R0,result)
    m.reg_write(UC_ARM_REG_PC,m.reg_read(UC_ARM_REG_LR))
for a in [0x112a4,0x112e4,0x11310,0x1133c,0x1c790,0x1c758]:
    m.hook_add(UC_HOOK_CODE,io,begin=BASE+a,end=BASE+a)
p=0x20004290
word(p+4,0x10000)
m.mem_write(p,b'PROG')
m.mem_write(p+500,b'PRED')
def scan():return b.call(BASE+0x1a754,p+528,p+524)
assert scan()==0xffffffff
b.w(p+528,255)
for n in range(33):
    word(p+28,n)
    i=n%16*stride
    assert b.call(BASE+0x1ae80,0)==1
    assert writes[-2:]==[('erase',i),('write',i)]
    if n:
        complete=flash[i:i+stride]
        for cut in (0,4,256,500,504,508):
            flash[i:i+stride]=complete[:cut]+b"\xff"*(stride-cut)
            assert scan()==lo+(n-1)%16*stride
        flash[i:i+stride]=complete
    assert scan()==lo+i,(n,hex(scan()))
    assert struct.unpack_from('<I',flash,i+28)[0]==n
print('PASS 33 saves and scans',hex(lo),stride)
assert b.call(BASE+0x24468,p)==0
assert b.call(BASE+0x1a8ac,1)==0x20000
print('PASS 192 interrupted writes before counter, native scan only')

# Proposed format, simulated only. Each slot has two independent erase sectors.
from zlib import crc32
start=0x30000
end=start+64*stride
assert lo+16*stride<=0x20000<start<end<=0x1e0000
def encode(slot,generation,payload):
    assert len(payload)==516
    body=struct.pack('<4sII',b'MTP1',slot,generation)+payload
    return body+struct.pack('<I',crc32(body))+b'DONE'
def valid(slot,data):
    if data[532:536]!=b'DONE':return None
    magic,key,gen=struct.unpack_from('<4sII',data)
    if magic!=b'MTP1' or key!=slot or crc32(data[:528])!=struct.unpack_from('<I',data,528)[0]:return None
    return gen,data[12:528]
def recover(slot,pair):
    return max(filter(None,(valid(slot,data) for data in pair)),default=None)
blank=b'\xff'*stride
banks=[[blank,blank] for slot in range(32)]
for gen in range(1,4):
    for slot,pair in enumerate(banks):
        old=recover(slot,pair)
        payload=bytes([slot,gen])*258
        data=encode(slot,gen,payload)
        target=gen%2
        for cut in range(len(data)):
            pair[target]=data[:cut]+blank[cut:]
            assert recover(slot,pair)==old
        pair[target]=data+blank[len(data):]
        assert recover(slot,pair)==(gen,payload)
        damaged=bytearray(pair[target])
        damaged[100]^=1
        assert recover(slot,[damaged,pair[1-target]])==old
for slot,pair in enumerate(banks):
    assert recover(slot,pair)==(3,bytes([slot,3])*258)
print('PASS model only: 32 slots, 96 saves, 51456 partial writes, 96 corruptions')

# Audit direct Thumb BL calls in the application, not indirect accesses.
rom=image[256:]
sites={0x11310:[],0x1133c:[],0x11360:[]}
for pos in range(0,0x60000-3,2):
    a,bits=struct.unpack_from('<HH',rom,pos)
    if a&0xf800!=0xf000 or bits&0xd000!=0xd000:continue
    s=(a>>10)&1
    i1=1^s^((bits>>13)&1)
    i2=1^s^((bits>>11)&1)
    dest=pos+4-(s<<24)+(i1<<23)+(i2<<22)+((a&1023)<<12)+((bits&2047)<<1)
    if dest in sites:sites[dest].append(pos)
print({hex(k):list(map(hex,v)) for k,v in sites.items()})
assert sites=={
    0x11310:[0x13732,0x13820,0x13914,0x13a04,0x1a284,0x1b01a,0x2355c],
    0x1133c:[0x136ec,0x137ce,0x138c2,0x139b2,0x1a25e,0x1aff2,0x23542],
    0x11360:[0x1a8e2]}
assert struct.unpack_from('<I',rom,0x23590)[0]==0x3ff000
# Exercise the stock program reset with a mock at the erase driver.
blocks=[]
def erase(m,pc,size,user):
    blocks.append(m.reg_read(UC_ARM_REG_R0))
    m.reg_write(UC_ARM_REG_R0,0)
    m.reg_write(UC_ARM_REG_PC,m.reg_read(UC_ARM_REG_LR))
m.hook_add(UC_HOOK_CODE,erase,begin=BASE+0x11360,end=BASE+0x11360)
b.call(BASE+0x1a8d8)
assert blocks==[1]
print('PASS stock program reset requests 64 KiB block 1')
