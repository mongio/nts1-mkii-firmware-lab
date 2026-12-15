"""NTS-1 mkII • Revisione 3. Generatore offline per Python 3.9+.

Tutti gli offset escludono l'intestazione di 256 byte. La mappa, ottenuta
seguendo il flusso Thumb-2, elenca solo istruzioni e puntatori verificati.
Il file di ingresso è sempre la versione Korg per Mac 1.3, mai la Rev 2.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct

ORIGINAL = 'f49601e5addacbeab2ef9741dff6640d4914fefb5fd200115ddee761d276c1fd'
MAP_SHA = '768b376aa73d67505fb23e8f037bad1d0812383f9f901b5e1d357504b2f86f97'
OUTPUT_SHA = '31f34b3256f78819a916c5ba447c336c2ae52bfaaec185f08e94768b03ad5102'
BASE = 0x08000000
PAGE = 0x20000
ENTRY, DESC, BALANCE, START = 0x57000, 0x57100, 0x571fc, 0x57200
NAME = 'NTS-1_mkII_v1_3_UP2_RIP_Rev3.vsb'

def sha(b):
    return hashlib.sha256(b).hexdigest()

def check(test, why):
    if not test:
        raise ValueError(why)

def get_map():
    raw = Path(__file__).with_name('map.json').read_bytes()
    check(sha(raw) == MAP_SHA, 'Mappa diversa da quella verificata')
    m = json.loads(raw)
    regions = [(int(a,16),int(b,16)) for a,b in m.pop('regions')]
    return regions, {k:[int(i,16) for i in v] for k,v in m.items()}

REGIONS, M = get_map()
def layout():
    out = START
    for a,b in REGIONS:
        check(0 <= a < b <= PAGE and (a|b|out)%4 == 0, 'Allineamento')
        yield a,b,out
        out += b-a

def move(i):
    for a,b,z in layout():
        if a <= i < b:
            return z + i-a
    return i

def u32(buf,p):
    return struct.unpack_from('<I',buf,p)[0]

def decode_branch(buf,p):
    a,b = struct.unpack_from('<HH',buf,p)
    check(a & 0xf800 == 0xf000 and b & 0xd000 in (0x9000,0xd000), 'B.W o BL atteso')
    s = (a>>10)&1
    i1 = 1 ^ s ^ ((b>>13)&1)
    i2 = 1 ^ s ^ ((b>>11)&1)
    off = -(s<<24) + (i1<<23) + (i2<<22) + ((a&1023)<<12) + ((b&2047)<<1)
    return p+4+off, bool(b&0x4000)

def branch(p,t,link=False):
    offset = t-p-4
    check(offset%2 == 0 and -(1<<24) <= offset < 1<<24, 'Salto fuori portata')
    s = (offset>>24)&1
    j1 = 1 ^ s ^ ((offset>>23)&1)
    j2 = 1 ^ s ^ ((offset>>22)&1)
    return struct.pack('<HH',0xf000 | s<<10 | ((offset>>12)&1023),
                       (0xd000 if link else 0x9000) | j1<<13 | j2<<11 | ((offset>>1)&2047))

def sum16(b):
    return sum(x[0] for x in struct.iter_unpack('<H',b)) & 65535

def build(raw):
    check(sha(raw)==ORIGINAL and len(raw)==0x80100, 'Richiesto il VSB Korg 1.3 originale esatto')
    d = raw[256:]
    out = bytearray(d)
    end = START + sum(b-a for a,b in REGIONS)
    check(end<=3*PAGE and all(x==255 for x in d[ENTRY:end]), 'Area libera non confermata')
    check(sum16(d)==0, 'Somma originale inattesa')
    for a,b,z in layout():
        out[z:z+b-a] = d[a:b]
    for p in M['internal_calls'] + M['external_calls']:
        target,link = decode_branch(d,p)
        q = move(p)
        out[q:q+4] = branch(q,move(target),link)
        check(decode_branch(out,q)==(move(target),link), 'Destinazione errata')
    for p in M['internal_pointers'] + M['external_pointers']:
        target = u32(d,p)-BASE-1
        check(not target%2 and move(target)!=target,'Puntatore Thumb inatteso')
        struct.pack_into('<I',out,move(p),BASE+move(target)+1)

    def put(p,data):
        if isinstance(data,str):
            data = bytes.fromhex(data)
        check(ENTRY<=p and p+len(data)<=end,'Fuori area aggiuntiva')
        out[p:p+len(data)] = data

    # Voci e nomi originali più due record identici nel formato.
    put(DESC,d[0x446b8:0x44708])
    for n,name in enumerate((b'UP2 ',b'RIP ')):
        p = DESC+96+5*n
        put(DESC+80+n*8,struct.pack('<IBBH',BASE+p,4,10+n,0))
        put(p,name+b'\0')
    for p in (0x1d2a0,0x1d2d0):
        check(u32(d,p)==BASE+0x446b8,'Tabella originale inattesa')
        put(move(p),struct.pack('<I',BASE+DESC))
    # Limiti di visualizzazione, selezione, incremento e riproduzione.
    for p in (0x1d25e,0x1d2a4,0x1d2e6,0x1d2ea,0x1ca2c):
        check(d[p]==9,'Limite originale inatteso')
        put(move(p),b'\x0b')

    # Diramazione su 12 casi. I primi dieci si ricavano dal TBB Korg.
    for src,dst in ((0x1ca30,ENTRY),(0x1d2b2,ENTRY+0x70),(0x1c98c,ENTRY+0x80)):
        put(move(src),branch(move(src),dst))
    put(ENTRY,'dfe801f0')                   # tbb [pc,r1]
    put(ENTRY+4,bytes(range(6,30,2)))
    cases = [move(0x1ca34+2*v) for v in d[0x1ca34:0x1ca3e]]
    up = cases[0]
    for j,dst in enumerate(cases+[ENTRY+0x40, ENTRY+0x50]):
        p = ENTRY+16+j*4
        put(p,branch(p,dst))

    # UP2. Si modifica l'indice di lettura r11 senza alterare r8.
    put(ENTRY+0x40,'0beb0b0b bbfbf9f0 09fb10bb')  # add, udiv, mls
    put(ENTRY+0x4c,branch(ENTRY+0x4c,up))
    # RIP. Alla prima emissione r8 = r11, alla seconda rimane r11+1.
    # Il firmware di base gestisce sia il ritorno a zero sia la direzione.
    put(ENTRY+0x50,'207b 0121 4840 2073 0128 08bf d846')
    put(ENTRY+0x5e,branch(ENTRY+0x5e,up))

    # +12 è il byte di fase azzerato anche dalle routine 1c7cc e 1c878.
    # Azzera la fase solo alla selezione di RIP o al suo nuovo attacco.
    put(ENTRY+0x70,d[0x1d2b2:0x1d2b6])
    put(ENTRY+0x74,'0b2a 01d1 0022 1a73')
    put(ENTRY+0x7c,branch(ENTRY+0x7c,move(0x1d2b6)))
    put(ENTRY+0x80,d[0x1c98c:0x1c990])
    put(ENTRY+0x84,'029b 0b2b 4ff00003 08bf 2373')
    put(ENTRY+0x90,branch(ENTRY+0x90,move(0x1c990)))

    # Conserva la somma additiva complessiva e lascia invariata la coda.
    struct.pack_into('<H',out,BALANCE,(65535-sum16(out)) & 65535)
    check(sum16(out)==0 and out[:PAGE]==d[:PAGE] and out[3*PAGE:]==d[3*PAGE:],
          'Verifica settori o somma fallita')
    allowed = {k+i for k in M['external_calls']+M['external_pointers'] for i in range(4)}
    check(all(i in allowed or x==y for i,(x,y) in enumerate(zip(d[:ENTRY],out[:ENTRY])))
          and out[end:]==d[end:], 'Differenze fuori dalle regioni dichiarate')
    result = raw[:256]+out
    check(not OUTPUT_SHA or sha(result)==OUTPUT_SHA,'Impronta finale imprevista')
    return result

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('originale',type=Path)
    parser.add_argument('--output',type=Path,default=Path(NAME))
    args = parser.parse_args()
    image = build(args.originale.read_bytes())
    with args.output.open('xb') as f:
        f.write(image)
    print(sha(image),args.output)
