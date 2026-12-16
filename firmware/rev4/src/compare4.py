"""Offline model of the sector comparison only. No USB or flash writes."""
import ctypes as c
import re
import struct
import sys
from pathlib import Path
from build4 import prev, build as build4
build=prev.build

if not __debug__:
    raise RuntimeError("Run without -O")
raw = Path(sys.argv[1]).read_bytes()
V = build4(raw)[0][256:]
d = raw[256:]
P = 131072
ll=c.CDLL('libLLVM-19.so')
for name in ['TargetInfo','Target','TargetMC','Disassembler','AsmPrinter']:
 getattr(ll,'LLVMInitializeARM'+name)()
ll.LLVMCreateDisasmCPU.restype=c.c_void_p
ctx=c.c_void_p(ll.LLVMCreateDisasmCPU(b'thumbv7em-none-eabi',b'cortex-m7', None,0,None,None))
assert ctx
def read(addr):return struct.unpack_from('<I',d,addr)[0]
def decode(a):
 buf=c.create_string_buffer(180)
 size=ll.LLVMDisasmInstruction(ctx,d[a:a+4],c.c_uint64(4),c.c_uint64(a),buf,180)
 asm=buf.value.decode().strip().replace('\t',' ')
 m=re.search(r'\[pc(, #(-?\d+))?\]',asm)
 if m:
  k=(a+4)//4*4+int(m.group(2) or 0)
  if k+4<=len(d):asm+=f' ;{k:05x}={read(k):08x}'
 if re.match(r'^b(\w\w?|\w\w\w)?(\.w)? #-?\d+$',asm):
  asm=asm.split('#')[0]+hex(a+4+int(asm.split('#')[-1]))
 if re.match(r'^cbn?z',asm):asm=asm.split('#')[0]+hex(a+4+int(asm.split('#')[-1]))
 return size or 2,asm
ops={}
for start,stop in [(0x63b6,0x642c),(0x6456,0x646e)]:
 p=start
 while p<stop:
  n,op=decode(p);ops[p]=(n,op.split(' ;')[0]);p+=n
def trial(flash,buf,i,available):
 pos=P*i;addr=0xc0000000+pos
 ram={0x24007b2c:addr+available,0x24007b28:addr,0x24007854:pos,0x240077dc:pos,0x2400780c:pos+P,0x240077e0:i,0x1ff1e880:512}
 reg={};pc=0x63b6;cnt=0
 def val(a):return int(a[1:]) if a[0]=='#' else reg[a]
 while pc not in (0x6428,0x6466,0x650c,0x6470):
  n,line=ops[pc]; here=pc;pc+=n
  cmd,raw=line.split(' ',1);cmd=cmd.split('.')[0];args=raw.replace('[','').replace(']','').split(', ');t=args[0]
  if cmd in ('ldr','ldrh'):
   base=args[1];adr=((here+4)&~3) if base=='pc' else val(base)
   if '],' in raw:reg[base]+=val(args[2])
   elif len(args)>2:adr+=val(args[2])
   if base=='pc':reg[t]=read(adr)
   elif base=='r9':
    reg[t]=struct.unpack_from('<H',flash,adr-0x8000000)[0];cnt+=1
   elif base=='r2' and cmd=='ldrh':
    reg[t]=struct.unpack_from('<H',buf,adr-0xc0000000)[0]
   else:reg[t]=ram[adr]
  elif cmd=='str':ram[val(args[1])]=val(t)
  elif cmd in ('mov','uxth'):reg[t]=val(args[1])
  elif cmd in ('add','adds','subs','sub','bic'):
   x,y=val(args[-2]),val(args[-1])
   reg[t]={'add':x+y,'adds':x+y,'subs':x-y,'sub':x-y,'bic':x&~y}[cmd]
  elif cmd=='cmp':
   cmp=val(t)-(val(args[1])<<(10 if len(args)==3 else 0))
  elif cmd in ('beq','bne','bhi','bhs'):
   if {'beq':cmp==0,'bne':cmp!=0,'bhi':cmp>0,'bhs':cmp>=0}[cmd]:pc=int(t,16)
  else:raise ValueError(line)
 if pc==0x6428:assert ram[0x24007854]==pos+P and ram[0x240077e0]==i+1 and cnt==P//2
 return hex(pc),cnt

r3=build(raw)[256:]
for label,a,b in [('Korg -> Rev 4',d,V),('Rev 4 -> Korg',V,d),('Rev 3 -> Rev 4',r3,V),('Rev 4 -> Rev 3',V,r3)]:
    result=[trial(a,b,i,len(b)-i*P) for i in range(4)]
    assert result[0]==result[-1]==('0x6428',65536)
    print(label,'full buffer, sectors 0..3:',result)
assert trial(d,V,0,P-2)==('0x6466',0)
print('OK: a short buffer does not take the equal-sector path')
