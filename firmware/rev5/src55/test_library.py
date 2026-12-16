"""Simulate the SDK2 device. Synthetic test units must never go to hardware."""
from pathlib import Path
import struct,zlib,sys
from playwright.sync_api import sync_playwright,expect
def pack(b):
    out=[]
    for i in range(0,len(b),7):
        a=b[i:i+7]
        out.append(sum((v>>7)<<j for j,v in enumerate(a)))
        out.extend(v%128 for v in a)
    return out
def device(data):
    global installed
    assert data[:6]==[240,66,48,0,1,115] and data[-1]==247
    cmd,m=data[6:8]
    if cmd==24:return [72,m]+pack(struct.pack('<I',16 if m in (1,4) else 8))
    s=data[8]
    if cmd==25:return [73,m,s]+([0]+pack(unit[:56]) if s==0 or installed else [])
    assert cmd==74 and s==1 and not installed
    for i in range(11,len(data)-1,8):
        received.extend(v+((data[i]>>j&1)<<7) for j,v in enumerate(data[i+1:min(i+8,len(data)-1)]))
    if data[9]==data[10]:
        assert received==struct.pack('<II',len(unit),zlib.crc32(unit))+unit
        installed=True
    return [35]
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path=sys.argv[1] if len(sys.argv)>1 else None)
    p=br.new_page()
    p.set_default_timeout(3500)
    p.on('dialog',lambda d:d.accept())
    p.expose_function('device',device)
    p.add_init_script("""
    const port=(name,id)=>Object.assign(new EventTarget(),{name,id,state:'connected',open:async()=>{}});
    const rx=port('NTS-1 mkII KNOB','i'),tx=port('NTS-1 mkII SOUND','o');
    tx.send=async msg=>{
      const reply=await device(msg);
      rx.dispatchEvent(Object.assign(new Event('midimessage'),{data:Uint8Array.from([...msg.slice(0,6),...reply,247])}))
    };
    Object.defineProperty(navigator,'requestMIDIAccess',{value:async()=>({inputs:new Map([['i',rx]]),outputs:new Map([['o',tx]])})});
    """)
    p.goto((Path(__file__).resolve().parents[3]/'web/MTXT-1-Editor.html').as_uri())
    p.click('#libTab')
    for m in range(1,5):
        installed=False;received=bytearray()
        unit=struct.pack('<6I20s12x',56,1280+m,0x20000,22,33,1,b'Demo')+bytes(range(256))*30
        p.set_input_files('#unitFile',dict(name='demo.nts1mkiiunit',mimeType='application/octet-stream',buffer=unit))
        p.click('#scanUnits')
        expect(p.locator('#putUnit')).to_be_enabled()
        p.select_option('#slot','0')
        assert p.is_disabled('#putUnit')
        p.select_option('#slot','1')
        p.click('#putUnit')
        expect(p.locator('#libMsg')).to_contain_text('verificata')
        assert installed
    print('PASS 4 banks, occupied slot guard, CRC32 and readback')
    br.close()
