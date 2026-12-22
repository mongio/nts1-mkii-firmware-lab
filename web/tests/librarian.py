"""Simulated Web MIDI only. Never send these synthetic fixtures to a synth."""
import struct,sys,zlib
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
root=Path(__file__).resolve().parents[2]
def header(m,name):
    return struct.pack('<6I20s12x',408,1280+m,0x20000,22,33,1,name.encode())+bytes(352)
def elf(m):
    h=header(m,'New')
    a=bytearray(7600)
    a[:6]=b'\x7fELF\1\1'
    struct.pack_into('<H',a,18,40)
    struct.pack_into('<I',a,32,52)
    struct.pack_into('<HHH',a,46,40,3,1)
    struct.pack_into('<II',a,108,172,14)
    a[172:186]=b'\0.unit_header\0'
    struct.pack_into('<I',a,132,1)
    struct.pack_into('<II',a,148,192,len(h))
    a[192:192+len(h)]=h
    return bytes(a)
def pack(b):
    out=[]
    for i in range(0,len(b),7):
        a=b[i:i+7]
        out.append(sum((v>>7)<<j for j,v in enumerate(a)))
        out.extend(v%128 for v in a)
    return out
units={(m,0):header(m,'Old') for m in range(1,5)}
received=bytearray()
requests=[]
def device(msg):
    assert msg[:6]==[240,66,50,0,1,115] and msg[-1]==247
    cmd,m,s=msg[6:9]
    requests.append((cmd,m,s))
    if cmd==25:
        if (m,s)==(1,4):return [73,m,s,0,1]
        h=units.get((m,s))
        return [73,m,s]+([0]+pack(h) if h else [])
    assert cmd==74
    if msg[9]==0:received.clear()
    for i in range(11,len(msg)-1,8):
        received.extend(v+((msg[i]>>j&1)<<7) for j,v in enumerate(msg[i+1:min(i+8,len(msg)-1)]))
    if msg[9]==msg[10]:
        f=elf(m)
        assert received==struct.pack('<II',len(f),zlib.crc32(f))+f
        units[m,s]=header(m,'New')
    return [35]
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path=sys.argv[1] if len(sys.argv)>1 else None)
    p=br.new_page()
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.on('dialog',lambda d:d.accept())
    p.expose_function('device',device)
    p.add_init_script("""
    const port=(name,id)=>Object.assign(new EventTarget(),{name,id,state:'connected',open:async()=>{},close:async()=>{}});
    const rx=port('NTS-1 mkII KNOB','i'),tx=port('NTS-1 mkII SOUND','o');
    tx.send=async msg=>{
      if(msg.length===3||msg[1]===125){
        if(!window.silence)for(const d of [[240,125,77,84,88,65,0,77,56,65^77^56,247]])rx.dispatchEvent(Object.assign(new Event('midimessage'),{data:Uint8Array.from(d)}));
        return
      }
      const reply=await device(msg);
      rx.dispatchEvent(Object.assign(new Event('midimessage'),{data:Uint8Array.from([...msg.slice(0,6),...reply,247])}))
    };
    Object.defineProperty(navigator,'requestMIDIAccess',{value:async()=>({sysexEnabled:true,inputs:new Map([['i',rx]]),outputs:new Map([['o',tx]])})});
    """)
    p.goto((root/'web/MTXT-1-Editor.html').as_uri())
    p.set_default_timeout(4500)
    assert not p.locator('#detect5,select#current,#number').count()
    p.click('#fwTab')
    expect(p.locator('#current')).to_have_text('Sconosciuta')
    p.click('#normalRead')
    expect(p.locator('#current')).to_contain_text('ID 056')
    p.evaluate('window.silence=true')
    p.click('#normalRead')
    expect(p.locator('#normalID')).to_contain_text('ID non rilevato')
    expect(p.locator('#current')).to_have_text('Sconosciuta')
    p.click('#synthTab')
    p.click('#libTab')
    p.select_option('#libCh','3')
    p.click('#scanUnits')
    expect(p.locator('#libMsg')).to_contain_text('43 liberi')
    assert len(requests)==48
    def select(m,n):
        p.locator('#banks section').nth([4,1,2,3].index(m)).locator('button').nth(n).click()
    def file(m):
        p.set_input_files('#unitFile',dict(name='test.nts1mkiiunit',mimeType='application/octet-stream',buffer=elf(m)))
    put=p.locator('#putUnit')
    file(1);select(1,5);expect(put).to_be_disabled()
    for m in [4,1,2,3]:
        select(m,2);file(m%4+1);expect(put).to_be_disabled()
        file(m);expect(put).to_be_enabled()
        put.click();expect(p.locator('#libMsg')).to_contain_text('verificata')
        select(m,1);expect(put).to_have_text('Sostituisci');put.click()
        expect(p.locator('#libMsg')).to_contain_text('verificata')
        assert units[m,0]==units[m,1]==header(m,'New')
    units[3,2]=header(3,'Changed')
    select(3,3);put.click()
    expect(p.locator('#libMsg')).to_contain_text('Slot cambiato')
    assert requests[-1]==(25,3,2)
    assert not errors,errors
    print('PASS normal ID, unknown, 48 reads, invalid slot, type mismatch, install, replace, CRC, stale selection')
    br.close()
