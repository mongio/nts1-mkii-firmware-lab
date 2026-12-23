"""Editor 6.6: channel discovery, CPU reading, suspension notice, RPN and CC1."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path=sys.argv[1] if len(sys.argv)>1 else None)
    p=br.new_page();p.set_default_timeout(4000)
    errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.add_init_script("""
    const port=(name,id)=>Object.assign(new EventTarget(),{name,id,state:'connected',open:async()=>{},close:async()=>{}});
    const rx=port('NTS-1 mkII KNOB','i'),tx=port('NTS-1 mkII SOUND','o');
    window.sent=[];window.load=43;window.shed=0;window.synth=6;window.mute=false;
    tx.send=d=>{d=Array.from(d);sent.push(d);
     if(mute||d[0]!==240||d[7]!==1||(d[6]!==synth&&!(d[6]===127&&d[8]===77)))return;
     const id=d[8],v=id===77?66:id===76?load:id===72?shed:0;if(id===72)shed=0;
     setTimeout(()=>rx.onmidimessage({data:[240,125,77,84,88,65,synth,id,v,65^synth^id^v,247]}),2)};
    Object.defineProperty(navigator,'requestMIDIAccess',{value:async()=>({inputs:new Map([['i',rx]]),outputs:new Map([['o',tx]])})});
    """)
    p.goto((Path(__file__).resolve().parents[1]/'MTXT-1-Editor.html').as_uri())
    p.click('#connect')
    expect(p.locator('#channel')).to_have_value('7')
    expect(p.locator('#fwBadge')).to_contain_text('6.6 · ID 066')
    expect(p.locator('#cpuLoad')).to_have_text('CPU 43%')
    p.evaluate('shed=8;load=71')
    expect(p.locator('#cpuLoad')).to_have_text('CPU 71% · REVERB sospeso, cambia TYPE')
    p.wait_for_timeout(1200);expect(p.locator('#cpuLoad')).to_contain_text('REVERB')
    p.click('#cpuLoad');expect(p.locator('#cpuLoad')).to_have_text('CPU 71%')
    p.click('#pageEG')
    p.evaluate('sent.length=0');p.select_option('#bendRange','12');p.locator('#modWheel').fill('40')
    assert [d for d in p.evaluate('sent') if d[0]!=240]==[[182,101,0],[182,100,0],[182,6,12],[182,101,127],[182,100,127],[182,1,40]]
    # No device on the bus: nothing but queries leaves the editor.
    p.evaluate('mute=true;sent.length=0');p.select_option('#channel','2');p.wait_for_timeout(1600)
    assert [d[6:9] for d in p.evaluate('sent')]==[[1,1,77],[127,1,77]],p.evaluate('sent')
    expect(p.locator('#cpuLoad')).to_be_hidden()
    assert not errors,errors
    p.evaluate('mute=false');p.select_option('#channel','3');expect(p.locator('#channel')).to_have_value('7')
    p.set_viewport_size(dict(width=375,height=800))
    assert p.locator('#voicePanel').evaluate('el=>el.scrollWidth<=el.clientWidth')
    p.set_viewport_size(dict(width=1200,height=900));p.evaluate('load=71;shed=8');p.wait_for_timeout(1300)
    if len(sys.argv)>2:p.screenshot(path=sys.argv[2])
    br.close()
    print('PASS channel discovery, CPU load, suspension notice, RPN 0, CC1, silent bus')
