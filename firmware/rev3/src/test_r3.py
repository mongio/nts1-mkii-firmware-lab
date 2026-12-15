"""Verifiche ripetibili, senza USB. Il modello esegue un sottoinsieme Thumb-2.
Si arresta prima della temporizzazione e sostituisce le chiamate periferiche.
Nessuna dipendenza esterna. Eseguire senza opzioni -O o -OO.
"""
import sys
import struct
from pathlib import Path
from build_r3 import (build,sha,check,move,NAME,OUTPUT_SHA,BASE,PAGE,M,
                      REGIONS,ENTRY,DESC,u32,sum16,decode_branch)
if not __debug__:
    raise RuntimeError('Usare python3 senza -O')
F = 0x2400f540
SP = 0x20001000
BUF = 0x20002000
STOP = 0xdead0000
MASK = 0xffffffff

def signed(x,n):
    return (x & ((1<<n)-1)) - ((x>>(n-1))&1)*(1<<n)

class Thumb:
    """Modello limitato alle istruzioni nei percorsi di test specificati."""
    def __init__(self,img):
        self.b = img
        self.mem = {}
        self.r = [0]*16
        self.r[13],self.r[14] = SP,STOP
        self.notes,self.displays = [],[]
        self.visited = set()

    def byte(self,p):
        if BASE<=p<BASE+len(self.b):
            return self.b[p-BASE]
        return self.mem[p]

    def word(self,p):
        return sum(self.byte(p+k)<<(8*k) for k in range(4))

    def store(self,p,x):
        for j in range(4):
            self.mem[p+j] = (x>>(8*j))&255

    def run(self,p,end=STOP):
        r,m,b = self.r,self.mem,self.b
        x,y,it = 0,0,[]
        def cond(k):
            return {0:x==y,1:x!=y,2:x>=y,8:x>y,9:x<=y,10:signed(x,32)>=signed(y,32)}[k]
        for _ in range(190):
            if p==end:
                assert not it
                return
            self.visited.add(p)
            if p in (0x9818,0x3591c,0x1959c,0x3bb0c):
                # Modello delle sole interfacce osservate nelle chiamate.
                if p==0x9818:
                    for k in range(r[2]):
                        m[r[0]+k]=self.byte(r[1]+k)
                elif p==0x3591c:
                    for k in range(r[2]):
                        m[r[0]+k]=r[1]&255
                elif p==0x1959c:
                    assert r[1:4]==[4,0,1000]
                    self.displays.append(bytes(self.byte(r[0]+i) for i in range(4)))
                else:
                    self.notes.append(tuple(r[:3]))
                p=r[14]
                continue
            a,h = struct.unpack_from('<HH',b,p)
            n = 4 if a>=0xe800 else 2
            q,p = p,p+n
            if it and not it.pop(0):
                continue
            u,v,w = a&7,(a>>3)&7,(a>>8)&7
            t,j,k = a&15,(h>>8)&15,h&15
            imm = a&255
            if n==4:
                if a&0xf800==0xf000 and h&0xd000 in (0x9000,0xd000):
                    p,link = decode_branch(b,q)
                    if link: r[14]=q+4
                elif a&0xfbc0==0xf000 and h&0xd000==0x8000:
                    off = ((a>>10&1)<<20)|((h>>11&1)<<19)|((h>>13&1)<<18)|((a&63)<<12)|((h&2047)<<1)
                    if cond(0):p=q+4+signed(off,21)
                elif a==0xe8df and h==0xf001:
                    p=q+4+b[q+4+r[1]]*2
                elif a&0xfff0==0xeb00:
                    shift=((h>>12)&7)*4+((h>>6)&3)
                    r[j]=(r[t]+(r[k]<<shift))&MASK
                elif a&0xfff0==0xfbb0 and h&0xf0f0==0xf0f0:
                    assert r[k]
                    r[j]=r[t]//r[k]
                elif a&0xfff0==0xfb00 and h&0xf0==0x10:
                    r[j]=(r[h>>12]-r[t]*r[k])&MASK
                elif a&0xfff0==0xf810:
                    r[h>>12]=self.byte(r[t]+r[k])
                elif a&0xfff0==0xf850:
                    r[h>>12]=self.word(r[t]+(r[k]<<((h>>4)&3)))
                elif a&0xfff0==0xf880:
                    m[r[t]+(h&4095)]=r[h>>12]&255
                elif a==0xf04f: r[j]=h&255
                elif a==0xf44f and h==0x737a: r[3]=1000
                elif a==0xf1bb and h==0x0f00: x,y=r[11],0
                elif a==0xf10b and h==0x0801: r[8]=r[11]+1
                elif a==0xfa5f: r[j]=r[k]&255
                elif a==0xfa54 and h==0xf080: r[0]=r[4]+(r[0]&255)
                elif a==0xf000 and h==3: r[0]&=3
                elif a==0xe9dd and h==0x2104: r[2],r[1]=self.word(SP+16),self.word(SP+20)
                elif a==0xfab3 and h==0xf383: r[3]=32-r[3].bit_length()
                elif a==0xea24 and h==0x74e4: r[4]&=~(signed(r[4],32)>>31)
                elif a==0xf1c5 and h==0x020d: r[2]=13-r[5]
                else: raise AssertionError((hex(q),hex(a),hex(h)))
            elif a&0xf800==0x2000: r[w]=imm
            elif a&0xf800==0x2800: x,y=r[w],imm
            elif a&0xf800==0x3000: r[w]=(r[w]+imm)&MASK
            elif a&0xf800==0x3800: r[w]=(r[w]-imm)&MASK
            elif a&0xf800==0x4800: r[w]=u32(b,((q+4)&~3)+4*imm)
            elif a&0xf800==0x7000: m[r[v]+((a>>6)&31)]=r[u]&255
            elif a&0xf800==0x7800: r[u]=self.byte(r[v]+((a>>6)&31))
            elif a&0xf800==0x9800: r[w]=self.word(r[13]+4*imm)
            elif a&0xff00==0x4600: r[u+((a>>4)&8)]=r[(a>>3)&15]
            elif a&0xff00==0x4400: r[u]+=r[(a>>3)&15]
            elif a&0xff00==0x4500: x,y=r[u+((a>>4)&8)],r[(a>>3)&15]
            elif a&0xff00==0xbf00: it=[cond((a>>4)&15)]*{8:1,15:4}[t]
            elif a&0xf000==0xd000:
                if cond((a>>8)&15):p=q+4+2*signed(imm,8)
            elif a&0xf800==0xe000: p=q+4+2*signed(a,11)
            elif a&0xfd00==0xb100:
                if r[u]==0:p=q+4+2*((a>>3)&31)+((a>>3)&64)
            elif a&0xfe00==0xb400:
                for i in [14]+list(reversed(range(8))):
                    if a&(256 if i==14 else 1<<i):
                        r[13]-=4
                        self.store(r[13],r[i])
            elif a&0xfe00==0xbc00:
                for i in list(range(8))+[15]:
                    if a&(256 if i==15 else 1<<i):
                        r[i]=self.word(r[13])
                        r[13]+=4
                        if i==15:p=r[15]
            elif a==0x4770: p=r[14]
            elif a&0xffc0==0xb2c0: r[u]=r[v]&255
            elif a&0xffc0==0xb280: r[u]=r[v]&65535
            elif a&0xffc0==0xb200: r[u]=signed(r[v],16)&MASK
            elif a&0xfe00==0x1c00: r[u]=r[v]+((a>>6)&7)
            elif a==0x181c:r[4]=(r[3]+r[0])&MASK
            elif a==0x4048:r[0]^=r[1]
            elif a==0x0080:r[0]<<=2
            elif a==0x095b:r[3]>>=5
            else: raise AssertionError((hex(q),hex(a)))
        raise AssertionError('Esecuzione senza ritorno')

    def invoke(self,point,i,j):
        self.r[0],self.r[1],self.r[14]=i&MASK,j,STOP
        self.run(move(point))
        assert self.r[13]==SP
        return self.r[0]

    def start(self,mode):
        self.r[3],self.r[4],self.r[5]=0,F,F-4
        self.store(SP+8,mode)
        self.run(move(0x1c98c),move(0x1c990))
        self.mem[F]=0

    def step(self,mode,length,chord):
        self.r[4],self.r[9],self.r[10],self.r[11]=F,length,chord,self.mem[F]
        for addr,val in ((8,mode),(12,48),(16,0x44),(20,0x55)):
            self.store(SP+addr,val)
        self.run(move(0x1cc10),move(0x1c9e6))
        assert 0<=self.mem[F]<length
        return self.notes[-1]

def tests(raw):
    assert sha(raw)==OUTPUT_SHA
    b=raw[256:]
    assert len(b)==4*PAGE and sum16(b)==0
    names=[s.ljust(4).encode() for s in 'UP DOWN U-D D-U CONV DIV C-D D-C RAND STOC UP2 RIP'.split()]
    for idx in list(range(13))+[255]:
        t=Thumb(b)
        t.mem[F+11]=7
        t.mem[F+12]=1
        assert t.invoke(0x1d258,idx,BUF)==(idx<12)
        t.invoke(0x1d2a4,idx,1)
        if idx<12:
            assert bytes(t.mem[BUF+i] for i in range(16))==bytes((36,idx,0))+names[idx]+bytes(9)
            assert t.displays==[names[idx]] and t.mem[F+11]==idx
            assert t.mem[F+12]==int(idx!=11)
        else:
            assert t.mem[F+11]==7 and not t.displays and BUF not in t.mem
        assert t.invoke(0x1d258,idx,0)==0
    changes=0
    for start in range(12):
        for delta in range(-32,33):
            t=Thumb(b)
            t.mem[F+11]=start
            expected=max(0,min(11,start+delta))
            assert t.invoke(0x1d2d8,delta,0)==t.mem[F+11]==expected
            assert not t.displays
            changes+=1
    print('OK  Menu, visualizzazione, selezione, indici fuori intervallo e',changes,'variazioni')
    # Ogni instradamento originale da 0 a 9, nessuno scambio di casi.
    for i in range(10):
        t=Thumb(b)
        t.store(SP+8,i)
        t.run(move(0x1ca2a),move(0x1ca34+2*b[0x1ca34+i]))
        assert ENTRY in t.visited
    print('OK  Destinazione dei 10 casi Korg alla diramazione principale')
    count=0
    chords=[(0,),(0,4,7),(0,5,7),(0,4,8),(0,3,7),(0,3,6)]
    for mode in (0,10,11):
        for ci,notes in enumerate(chords):
            for length in range(1,25):
                t=Thumb(b)
                t.mem[F+12]=1
                t.invoke(0x1d2a4,mode,0)
                t.start(mode)
                assert t.mem[F+12]==int(mode!=11)
                for k in range(4*length):
                    want=(k*2 if mode==10 else k//2 if mode==11 else k)%length
                    octv,j=divmod(want,len(notes))
                    pitch=48+notes[j]+12*(octv%4)
                    assert t.step(mode,length,ci)==(pitch,0x55,0x44),(mode,ci,length,k,t.notes[-1],pitch)
                    assert t.mem[F]==((k+1)//2 if mode==11 else k+1)%length
                    assert t.mem[F-4]==(((k+1)//((2 if mode==11 else 1)*length))%2)
                    count+=1
                if mode==11:
                    t.step(mode,length,ci)
                    assert t.mem[F+12]==1
                    t.start(mode)
                    assert t.mem[F+12]==0
                    t.step(mode,length,ci)
                    assert t.mem[F]==0 and t.mem[F+12]==1
    print('OK ',count,'emissioni simulate per UP, UP2 e RIP, 6 accordi, lunghezze 1–24')
    print('OK  Riattacco di RIP a metà coppia, 144 combinazioni')
    print('SHA-256',sha(raw))

if __name__=='__main__':
    if len(sys.argv) not in (2,3):
        raise SystemExit("python3 test_r3.py original.vsb [rev3.vsb]")
    img = build(Path(sys.argv[1]).read_bytes())
    if len(sys.argv)==3:
        assert img == Path(sys.argv[2]).read_bytes()
        print('OK  Ricostruzione identica dal VSB Korg')
    tests(img)
