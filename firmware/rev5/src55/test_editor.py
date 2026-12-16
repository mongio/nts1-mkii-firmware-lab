"""Playwright + ARM integration. Simulates only USB and the hardware peripherals."""
from test5 import board,build,Path,sys
from playwright.sync_api import sync_playwright,expect
root=Path(__file__).resolve().parents[3]
img,sym=build(Path(sys.argv[1]).read_bytes())
b=board(img,sym)
from test_probe import setup
flash,log=setup(b)
def send(msg):
    if msg[1:]==[105,105]:b.call("work55")
    b.cc(*msg[1:])
    if b.answers:
        data=b.answers.pop()
        return [list(data[:3]),list(data[3:])]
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
    p.click('#detect5')
    status=p.locator('#deviceStatus')
    expect(status).to_contain_text('ID 055')
    p.click('#probe54')
    expect(status).to_contain_text('FF 64/64',timeout=12000)
    flash[-1]=0
    p.click('#probe54')
    expect(status).to_contain_text('FF 63/64',timeout=12000)
    flash[0]=0
    p.click('#probe54')
    expect(status).to_contain_text('124')
    p.click('#seqTab');p.click('#write5')
    expect(status).to_contain_text('Apri ARP2')
    for _ in range(2):
        b.key(6,1);b.key(6,0)
    p.click('#write5')
    expect(status).to_contain_text('8 passi verificati')
    p.click('#seqClear');p.click('#read5')
    expect(status).to_contain_text('8 passi letti')
    assert p.locator('.cell button').first.get_attribute('aria-pressed')=='true'
    p.select_option('#language','en');p.click('#synthTab')
    p.select_option('#sw5','64');p.select_option('#rat5',index=2)
    p.click('#rhythm5');expect(status).to_contain_text('ARP2 · OK')
    p.select_option('#pat5',index=5);p.fill('#prob5','67');p.click('#rhythm5')
    expect(status).to_contain_text('ARP2 · OK')
    p.fill('#prob5','0');p.click('#pull5');expect(p.locator('#prob5')).to_have_value('67')
    b.key(6,1);b.key(6,0)
    for _ in range(2):
        b.key(7,1);b.key(7,0)
    p.click('#seqTab')
    p.select_option('#pat6',index=5);p.fill('#prob6','82');p.click('#rhythm6')
    expect(status).to_contain_text('SEQ2 · OK')
    p.fill('#prob6','0');p.click('#pull6');expect(p.locator('#prob6')).to_have_value('82')
    p.check('#live6');b.pot(2,0);expect(p.locator('#prob6')).to_have_value('0')
    assert not errors,errors
    br.close()
    print('PASS editor to ARM')
