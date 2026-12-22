"""Playwright + ARM integration. Simulates only USB and the hardware peripherals."""
from test_core import board,build,Path,sys,BASE,UC_HOOK_CODE
from playwright.sync_api import sync_playwright,expect
root=Path(__file__).resolve().parents[3]
img,sym=build(Path(sys.argv[1]).read_bytes())
b=board(img,sym)
for t in (1,350,540,730,920,1110,1300):b.timer(t)
for address in [0x1a088,0x1a0e0]:
    b.m.hook_add(UC_HOOK_CODE,b.mock,begin=BASE+address,end=BASE+address)
def send(msg):
    assert not (len(msg)==3 and msg[0]&240==176 and msg[1] in (80,81,85,104,105,106,111,112))
    if len(msg)==1:
        b.w(0x240001c3,1);b.w(0x20004278,1);b.wire(msg);b.timer(1800);return []
    if msg[0]==240:
        b.wire(msg)
        if msg[7]==4:b.timer(1800)
    else:
        for i in range(0,len(msg),3):b.rawcc(*msg[i+1:i+3])
    if b.answers:
        b.answers.pop()
        return [list(b.packets.pop())]
    return []
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path=sys.argv[2] if len(sys.argv)>2 else None)
    p=br.new_page()
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.on('dialog',lambda dialog:dialog.accept())
    p.expose_function('arm',send)
    p.add_init_script("""
    const port=(name,id)=>({name,id,state:'connected',close:async()=>{}});
    const rx=port('NTS-1 mkII KNOB','i'),tx=port('NTS-1 mkII SOUND','o');
    let chain=Promise.resolve();
    tx.send=msg=>{chain=chain.then(async()=>{for(const data of await arm(msg))rx.onmidimessage({data})})};
    Object.defineProperty(navigator,'requestMIDIAccess',{value:async()=>({inputs:new Map([['i',rx]]),outputs:new Map([['o',tx]])})});
    """)
    p.goto((root/'web/MTXT-1-Editor.html').as_uri())
    p.set_default_timeout(3000)
    print(errors)
    p.click('#connect')
    p.select_option('#portIn','i');p.select_option('#portOut','o')
    expect(p.locator('#fwBadge')).to_contain_text('6.5 · ID 065')
    b.call('stop4')
    p.click('#pageEG')
    for cc,on,expected in [(64,127,'HOLD ON'),(68,0,'LEGATO OFF'),(64,0,'HOLD OFF'),(68,127,'LEGATO ON')]:
        p.click(f'#egLive [data-live="{cc}"][value="{on}"]')
        expect(p.locator('#egState')).to_contain_text(expected)
    p.click('[data-live="80"]');p.click('[data-live="81"][value="127"]')
    expect(p.locator('#gMode')).to_have_text('AUTO · EXP')
    p.locator('#gTime').fill('127');p.click('#egRefresh')
    expect(p.locator('#gMs')).to_have_text('5000 ms')
    status=p.locator('#deviceStatus')
    assert p.locator('#detect5').count()==0
    p.click('#libTab');p.click('#bPreset');p.click('#presetHelp');expect(p.locator('#libMsg')).to_contain_text('P01–P32');p.click('#leaveLib')
    p.click('#pageSEQ')
    assert p.locator('#grid .cell').count()==8
    assert not p.locator('#play,#stop,#capture,#bpm,#division,#length,#seqSlot,#pages,[data-key=rat]').count()
    p.locator('.cell button').first.click()
    p.locator('[data-key=note]').first.select_option('67')
    p.locator('[data-key=vel]').first.fill('108')
    p.locator('[data-key=gate]').first.fill('83')
    b.w(0x2400f725,1)
    p.click('#write5')
    expect(status).to_contain_text('Ferma il sequencer')
    b.w(0x2400f725,0)
    p.click('#write5')
    expect(status).to_contain_text('8 passi verificati')
    assert not b.r(0x2400f724)
    p.click('#seqStart')
    expect(p.locator('#transportState')).to_have_text('In riproduzione')
    assert b.r(0x2400f725)==1
    p.click('#seqStop')
    expect(p.locator('#transportState')).to_have_text('Fermo')
    assert b.r(0x2400f725)==0
    p.click('#seqClear');p.click('#read5')
    expect(status).to_contain_text('8 passi letti')
    assert p.locator('.cell button').first.get_attribute('aria-pressed')=='true'
    for field,v in [('note','67'),('vel','108'),('gate','83')]:
        expect(p.locator('[data-key='+field+']').first).to_have_value(v)
    p.select_option('#language','en');p.click('#synthTab');p.click('#pageARP')
    p.select_option('#sw5','64');p.select_option('#rat5',index=2)
    p.click('#rhythm5');expect(status).to_contain_text('ARP · OK')
    p.select_option('#pat5',index=5);p.fill('#prob5','67');p.click('#rhythm5')
    expect(status).to_contain_text('ARP · OK')
    p.fill('#prob5','0');p.click('#pull5');expect(p.locator('#prob5')).to_have_value('67')
    p.click('#pageSEQ')
    p.select_option('#pat6',index=5);p.fill('#prob6','82');p.click('#rhythm6')
    expect(status).to_contain_text('SEQ · OK')
    p.fill('#prob6','0');p.click('#pull6');expect(p.locator('#prob6')).to_have_value('82')
    for _ in range(2):b.key(7,1);b.key(7,0)
    p.check('#live6');b.pot(2,0);expect(p.locator('#prob6')).to_have_value('0')
    assert not errors,errors
    br.close()
    print('PASS editor to ARM')
