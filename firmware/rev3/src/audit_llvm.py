"""Controllo opzionale con la libreria condivisa LLVM 19 su Linux.
Esegue una visita statica dalla lista degli ingressi, sulle due immagini.
Non richiede alcun dispositivo. Passare il percorso del VSB Korg 1.3.
"""
import ctypes as c
import collections
import sys
import re
import struct
from pathlib import Path
from build_r3 import M, REGIONS as R, move, BASE, layout, NAME, ENTRY, build
if not __debug__:
    raise RuntimeError("Usare python3 senza -O")
raw = Path(sys.argv[1]).read_bytes()
d = raw[256:]
result = build(raw)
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
tablecounts={0x14e88:4,0x1605e:5,0x161d4:12,0x1626e:4,0x1630a:4,0x16372:4,0x16472:6,0x17a6a:4,0x17fa0:8,0x181e6:18,0x1868c:22,0x186f0:4,0x187b0:22,0x18b0a:3,0x18d40:4,0x1b0f6:32,0x1b7d0:41,0x1c4b2:6,0x1c9cc:6,0x1ca30:10}
def where(i):
 return next(((a,b) for a,b in R if a<=i<b),None)
def half(i):return struct.unpack_from('<H',d,i)[0]
def decode0(i):
 # drain decoder IT state
 for q in range(4):decode(0x1838e)
 return decode(i)
def walk(roots,where=where,counts=tablecounts,jumptable=0x18390):
 todo=list(roots)
 code={};data=set();calls={};branches={};lits={};other=[];edges=collections.defaultdict(list);it=set()
 def mark(i,n):data.update(range(i,i+n))
 def go(t):
  edges[i].append(t)
  if where(t):todo.append(t)
 while todo:
  i=todo.pop()
  if i in code:continue
  assert where(i),hex(i)
  n,op=decode0(i)
  if not op:raise ValueError(hex(i))
  code[i]=(n,op)
  jump=False
  if op.startswith('it'):
   for _ in range(len(op.split()[0])-1):
    j=j+decode0(j)[0] if _ else i+2
    it.add(j)
  if '[pc,' in op or '[pc]' in op:
   if ';' in op:
    q=int(op.split(';')[-1].split('=')[0],16)
    mark(q,4); lits[i]=q
    if where(q)!=where(i):other.append(('lit',hex(i),op))
   elif op.startswith(('tbb','tbh')):
    width=1 if 'tbb' in op else 2
    lim=counts[i];jump=True;mark(i+4,lim*width)
    for k in range(i+4,i+4+lim*width,width):go(i+4+2*(d[k] if width==1 else half(k)))
   else:other.append((hex(i),op))
  elif op.startswith('adr '):
   q=((i+4)&~3)+int(op.split('#')[1])
   if q!=jumptable:other.append((hex(i),op))
   lits[i]=q
  elif op.startswith('ldr.w pc') and i==jumptable-6:
   mark(jumptable,88);jump=True
   for k in range(jumptable,jumptable+88,4):go(read(k)-0x8000001)
  elif op.startswith(('pop ','pop.w ','ldm','bx ')) and ('pc' in op or op.startswith('bx ')):jump=True
  elif re.match('^(b[a-z.]*|cbn?z r[0-9]+,) (0x|-0x)',op):
   t=int(op.split()[-1],16);kind=op.split()[0];branches[i]=(kind,t);go(t)
   if n==4 and kind in ('b.w','bl'):calls[i]=(kind,t)
   elif where(t)!=where(i):other.append(('ext branch',hex(i),op))
   if kind in ('b','b.w'):jump=True
  elif 'pc' in op:other.append(('PC',hex(i),op))
  if not jump or i in it:
   if where(i+n)!=where(i):other.append(('fall',hex(i),op))
   go(i+n)
 return code,data,calls,branches,lits,other,edges,it

def where3(x):
    if ENTRY<=x<ENTRY+0x94:
        return (ENTRY,ENTRY+0x94)
    return next(((z,z+b-a) for a,b,z in layout() if z<=x<z+b-a),None)

def no_overlap(code,data):
    used=set()
    for i,(n,_) in code.items():
        assert i%2==0 and set(range(i,i+n)).isdisjoint(used)
        used.update(range(i,i+n))
    assert data.isdisjoint(used)

def call(i):
    n,op=decode0(i)
    assert n==4 and op.split()[0] in ('b.w','bl')
    return op.split()[0],int(op.split()[1],16)

def entries():
    roots={p:call(p)[1] for p in M['external_calls']}
    for p in M['external_pointers']:
        assert read(p)&1
        roots[p]=read(p)-BASE-1
    return roots

roots0=entries()
assert len(roots0)==13
c0,dat0,ca0,b0,l0,o0,e0,it0=walk(roots0.values())
assert not o0 and len(c0)==6124 and len(ca0)==536 and len(l0)==376
assert set(ca0)==set(M['internal_calls'])
no_overlap(c0,dat0)
assert set(tablecounts).issubset(c0)
ext0={k:call(k) for k in M['external_calls']}
ptr0={k:read(k) for k in M['internal_pointers']}
d=result[256:]
assert entries()=={k:move(q) for k,q in roots0.items()}
for p,(kind,t) in ext0.items():
    assert call(p)==(kind,move(t))
for p,t in ptr0.items():
    assert read(move(p))==BASE+1+move(t-BASE-1)
counts={move(k):v for k,v in tablecounts.items() if k!=0x1ca30}
counts[ENTRY]=12
c3,dat3,ca3,b3,l3,o3,e3,it3=walk(entries().values(),where3,counts,move(0x18390))
assert not o3 and len(c3)==6162
no_overlap(c3,dat3)
assert set(counts).issubset(c3)
assert {p for p in c0 if move(p) not in c3}=={0x1d2b4,0x1c98e}
hooks={0x1ca30:ENTRY,0x1d2b2:ENTRY+0x70,0x1c98c:ENTRY+0x80}
limits={0x1ca2c,0x1d2a4,0x1d25e,0x1d2e6,0x1d2ea}
for p,(kind,t) in ca0.items():
    assert ca3[move(p)]==(kind,move(t)),hex(p)
for p,v in l0.items():
    assert l3[move(p)]==move(v),hex(p)
for p,(n,_) in c0.items():
    if p in (0x1d2b4,0x1c98e): continue
    if p in hooks:
        assert e3[move(p)]==[hooks[p]]
        assert p not in it0
        continue
    assert e3[move(p)]==[move(t) for t in e0[p]],hex(p)
    if p not in ca0 and p not in limits:
        assert d[p:p+n]==d[move(p):move(p)+n]
    if p in limits:
        assert d[p]==9 and d[move(p)]==11
assert e3[ENTRY]==[ENTRY+16+i*4 for i in range(12)]
for i,t in enumerate(e0[0x1ca30]):
    assert ca3[ENTRY+16+4*i]==('b.w',move(t))
for p,t in ((0x38,ENTRY+0x40),(0x3c,ENTRY+0x50),(0x4c,move(0x1cb0c)),
            (0x5e,move(0x1cb0c)),(0x7c,move(0x1d2b6)),(0x90,move(0x1c990))):
    assert ca3[ENTRY+p]==('b.w',t)
assert it3=={move(i) for i in it0}|{ENTRY+0x5c,ENTRY+0x8e}
print('OK  13 ingressi verificati, 22 puntatori interni')
print('OK  536 istruzioni B.W/BL e 376 riferimenti relativi al PC')
print('OK  Flusso statico delle regioni analizzate, 6124 istruzioni di base e 6162 nella R3')
