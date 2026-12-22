"""Playwright to ARM preset protocol and simulated SDK2 transport."""
from test_remote import *
from playwright.sync_api import sync_playwright,expect
import tempfile,json,struct,zlib
root=Path(__file__).resolve().parents[3]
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
sim.flash[:]=bytes([255])*len(sim.flash)
unit=elf(4)
installed=True
bad=False
received=bytearray()
def bridge(msg):
    global installed
    if msg[:2]==[240,125]:
        assert msg[:7]==[240,125,77,84,88,1,0] and msg[9:]==[1^msg[7]^msg[8],247]
        v=send([104,105,106,111,112][msg[7]],msg[8])
        return [] if v is None else [list(b.packets[-1])]
    if len(msg)==3:
        v=send(*msg[1:])
        if v is not None:return [[176,111,msg[2]],[176,112,v]]
        return []
    if msg[6]==14:
        assert len(msg)==8
        return [msg[:6]+[81]+pack(sim.flash[:32])+[247]]
    if msg[6]==81:
        assert len(msg)==45
        body=msg[7:-1]
        data=bytes(v+((body[i]>>j&1)<<7) for i in range(0,37,8) for j,v in enumerate(body[i+1:i+8]))
        assert data[:15]==sim.flash[:15] and data[16:24]==sim.flash[16:24] and data[28:]==sim.flash[28:32]
        sim.flash[:32]=data
        return [msg[:6]+[35,247]]
    cmd,k,i=msg[6:9]
    prefix=msg[:6]
    if cmd==25:return [prefix+[73,k,i]+([0]+pack(header(k,'New')) if installed and (k,i)==(4,3) else [])+[247]]
    assert (k,i)==(4,3)
    raw=struct.pack('<II',len(unit),zlib.crc32(unit))+unit
    if cmd==26:
        raw=raw[:4]+(bytes([1,0,0,0]) if bad else bytes(4))+raw[8:]
        return [prefix+[74,k,i,j,2]+pack(raw[j*3573:(j+1)*3573])+[247] for j in range(3)]
    assert cmd==74
    for a in range(11,len(msg)-1,8):
        received.extend(v+((msg[a]>>j&1)<<7) for j,v in enumerate(msg[a+1:min(a+8,len(msg)-1)]))
    if msg[9]==msg[10]:
        assert received==raw
        installed=True
    return [prefix+[35,247]]
with sync_playwright() as pw,tempfile.TemporaryDirectory() as tmp:
    br=pw.chromium.launch(executable_path=sys.argv[2] if len(sys.argv)>2 else None)
    page=br.new_page()
    page.set_default_timeout(7000)
    page.on('dialog',lambda d:d.accept())
    page.on('pageerror',lambda e:print(e))
    page.expose_function('bridge',bridge)
    page.add_init_script("""
    window.showSaveFilePicker=async({suggestedName})=>({name:suggestedName,createWritable:async()=>({write:async blob=>{const a=document.createElement("a");a.href=URL.createObjectURL(blob);a.download=suggestedName;a.click()},close:async()=>{}})});
    const port=(name,id)=>Object.assign(new EventTarget(),{name,id,state:'connected',open:async()=>{},close:async()=>{}});
    const rx=port('NTS-1 mkII KNOB','i'),tx=port('NTS-1 mkII SOUND','o');
    let queue=Promise.resolve();
    tx.send=msg=>{queue=queue.then(async()=>{for(const r of await bridge(msg))rx.dispatchEvent(Object.assign(new Event('midimessage'),{data:Uint8Array.from(r)}))})};
    Object.defineProperty(navigator,'requestMIDIAccess',{value:async()=>({sysexEnabled:true,inputs:new Map([['i',rx]]),outputs:new Map([['o',tx]])})});
    """)
    page.goto((root/'web/MTXT-1-Editor.html').as_uri())
    click=page.click
    def status(text):expect(page.locator('dialog[open] [role=status]').first).to_contain_text(text,timeout=10000)
    def download(id,name):
        click('#'+id)
        print(id,flush=True)
        with page.expect_download() as dl:click('#save61')
        path=Path(tmp)/name
        dl.value.save_as(path)
        return path
    from test_global import seed
    seed();sim.flash[19:24]=bytes([128,234,254,1,7])
    click('#globalTab');click('#gRead');status('CH 1')
    assert page.locator('#gGrid select').count()==18
    page.select_option('#gl11',index=5);page.select_option('#gl16','1');page.select_option('#gl17','2')
    click('#gWrite');status('CH 6')
    assert sim.flash[15]==5 and sim.flash[27]==11
    # Simulate reboot, use the saved channel and confirm both PC flags.
    m.mem_write(0x240001b8,bytes(sim.flash[:32]))
    page.select_option('#globalCh','6')
    click('#gRead');status('CH 6')
    assert page.locator('#gl16').evaluate('el=>el.selectedIndex')==1
    assert page.locator('#gl15').evaluate('el=>el.selectedIndex')==1
    assert page.locator('#gl17').evaluate('el=>el.selectedIndex')==2
    status('PC.r e PC.t verificati')
    page.select_option('#gl16','0')
    sim.flash[21]^=1
    click('#gWrite');status('Rileggi Global')
    assert sim.flash[27]==11
    sim.flash[21]^=1
    sim.flash[15]=0
    m.mem_write(0x240001b8,bytes(sim.flash[:32]))
    click('#leaveGlobal')
    click('#libTab');click('#bPreset')
    click('#pRead');status('0 / 32')
    click('#pSave');status('OK')
    item=download('pExport','one.mtxtpreset')
    assert item.stat().st_size==536
    click('[data-p="6"]')
    page.set_input_files('#presetFile',item)
    click('#pImport');status('P07 · Importa')
    click('#pLoad');status('P07 · Carica')
    click('#bUnit');click('#scanUnits');status('47 liberi')
    page.locator('#banks section').first.locator('button').nth(4).click()
    bad=True
    click('#uExport');status('CRC32')
    assert not page.locator('#ready61').is_visible()
    bad=False
    click("#scanUnits");status("47 liberi")
    page.locator("#banks section").first.locator("button").nth(4).click()
    assert download('uExport','one.nts1mkiiunit').read_bytes()==unit
    click("#bPreset")
    presets=download('pBackup','preset.mtxtbackup')
    status('32 slot letti · 2 occupati · 30 vuoti')
    archive=download('allBackup','bank.mtxtbackup')
    assert len(json.loads(json.loads(archive.read_text())['body'])['records'])==80
    sim.flash[:]=bytes([255])*len(sim.flash)
    installed=False
    page.set_input_files('#archiveFile',archive)
    click('#restore');status('Ripristino verificato')
    assert installed and read(0) and read(6)
    print('PASS 80-slot backup, single files, recall and restore')
    br.close()
