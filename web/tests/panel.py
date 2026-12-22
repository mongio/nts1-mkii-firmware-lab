"""Offline Playwright tests for the three controls, keyboard and transport-free clock."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=sys.argv[1] if len(sys.argv)>1 else None)
    p = br.new_page(has_touch=True)
    p.set_default_timeout(3000)
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.add_init_script("""
    const port=(name,id)=>Object.assign(new EventTarget(),{name,id,state:'connected',open:async()=>{},close:async()=>{}});
    const rx=port('KNOB','i'),tx=port('SOUND','o');
    window.sent=[];
    tx.send=(data,t)=>{if(data[0]===240&&data[8]===77){receive([240,125,77,84,88,65,data[6],77,60,65^data[6]^77^60,247])}else sent.push([Array.from(data),t])};
    window.receive=data=>rx.onmidimessage({data});
    Object.defineProperty(navigator,'requestMIDIAccess',{value:async()=>({inputs:new Map([['i',rx]]),outputs:new Map([['o',tx]])})});
    """)
    p.goto((Path(__file__).resolve().parents[1]/'MTXT-1-Editor.html').as_uri())
    def messages():
        return p.evaluate('sent.splice(0).map(x=>x[0])')
    p.click('#connect')
    p.select_option('#portIn','i')
    p.select_option('#portOut','o')
    p.select_option('#channel','3')
    expect(p.locator('#fwBadge')).to_contain_text('6.0 · ID 060')
    assert p.locator('#keybed button').count()==18
    assert p.locator('#rotors .dial').count()==3
    assert not messages()
    assert p.locator('nav button').all_inner_texts()==['Editor MIDI','Librarian','Global','Installer USB']
    p.click('#pageSEQ')
    p.click('#seqStart')
    p.click('#seqStop')
    assert messages()==[[250],[252]]
    p.click('#globalTab')
    expect(p.locator('#globalDialog')).to_be_visible()
    expect(p.locator('#library')).to_be_hidden()
    assert not p.locator('#globalDialog #bPreset,#globalDialog #presetHelp,#globalDialog #uBackup').count()
    p.click('#leaveGlobal')
    p.click('#libTab')
    expect(p.locator('#globalDialog')).to_be_hidden()
    p.click('#bPreset')
    expect(p.locator('#presetHelp')).to_be_visible()
    p.click('#leaveLib')
    for page,name,cc,value in [('OSC','VPM',53,84),('FILTER','HP 4',42,90),('EG','AR Loop',14,75),
                               ('MOD','Fuzz',88,112),('DELAY','Doubling',89,108),('REVERB','Horror',90,110),
                               ('ARP','DOWN',117,10)]:
        p.click('#page'+page)
        p.select_option('#panelType',label=name)
        assert messages()==[[178,cc,value]]
    p.evaluate('receive([178,117,127])')
    expect(p.locator('#panelType')).to_have_value('11')
    p.locator('#rotors .dial').last.press('ArrowUp')
    expect(p.locator('#rotors output').last).to_have_text('121 BPM')
    assert not messages()
    p.click('#clockToggle')
    p.wait_for_timeout(160)
    p.click('#clockToggle')
    ticks=p.evaluate('sent.splice(0)')
    assert all(data==[248] for data,t in ticks)
    assert abs(ticks[1][1]-ticks[0][1]-60000/(121*24))<0.01
    for page,pair in [('OSC',[24,26]),('FILTER',[46,45]),('EG',[21,20])]:
        p.click('#page'+page)
        p.click('#secondLayer')
        for i in [1,2]:
            p.locator('#rotors .dial').nth(i).press('ArrowUp')
        assert [x[1] for x in messages()]==pair
    for page,cc,left,right in [('OSC',26,'Pitch','Shape'),('FILTER',45,'Salita','Discesa')]:
        p.click('#page'+page)
        p.click('#secondLayer')
        dial=p.locator('#rotors .dial').last
        depth=p.locator('#rotors output').last
        for raw,expected in [(0,left+' 100'),(63,left+' 2'),(64,'0'),(65,right+' 2'),(127,right+' 100')]:
            p.evaluate(f'receive([178,{cc},{raw}])')
            expect(depth).to_have_text(expected)
        assert not messages()
        dial.dblclick()
        expect(depth).to_have_text('0')
        assert messages()==[[178,cc,64]]
        dial.press('ArrowLeft')
        p.click('.centerDepth')
        assert messages()==[[178,cc,63],[178,cc,64]]
    for page,cc in [('DELAY',33),('REVERB',36)]:
        p.click('#page'+page)
        slider=p.locator('#wetLevel')
        display=p.locator('#blend output')
        slider.press('Home')
        expect(display).to_have_text('Dry 100')
        p.click('#balanced')
        expect(display).to_have_text('Bilanciato')
        slider.press('End')
        expect(display).to_have_text('Wet 100')
        assert messages()==[[178,cc,0],[178,cc,64],[178,cc,127]]
        p.evaluate(f'receive([178,{cc},64])')
        expect(slider).to_have_value('64')
        assert not messages()
    p.click('#pageMOD')
    expect(p.locator('#blend')).to_be_hidden()
    p.click('#pageOSC')
    p.evaluate("panel.catalog('o',{4:[{id:1,name:'Wave'},null,{id:5,name:'Grain'}]})")
    p.select_option('#panelType',label='03 · Grain')
    assert messages()==[[178,53,112]]
    p.click('#pageOSC')
    p.keyboard.down('a')
    p.keyboard.down('d')
    p.select_option('#channel','2')
    p.keyboard.up('a')
    p.keyboard.up('d')
    assert messages()==[[146,60,100],[146,64,100],[130,60,0],[130,64,0]]
    p.evaluate('receive([145,64,102])')
    expect(p.locator('#keybed .active')).to_have_count(1)
    p.evaluate('receive([145,64,0])')
    expect(p.locator('#keybed .active')).to_have_count(0)
    assert not messages()
    p.locator('#keybed').scroll_into_view_if_needed()
    def point(note):
        box=p.locator(f'#keybed [data-note="{note}"]').bounding_box()
        return dict(x=box['x']+box['width']/2,y=box['y']+box['height']-12,id=note)
    a,b=point(60),point(64)
    p.mouse.move(a['x'],a['y'])
    p.mouse.down()
    p.mouse.move(b['x'],b['y'])
    p.mouse.up()
    assert messages()==[[145,60,100],[129,60,0],[145,64,100],[129,64,0]]
    cdp=p.context.new_cdp_session(p)
    for event,points in [('touchStart',[a,b]),('touchCancel',[])]:
        cdp.send('Input.dispatchTouchEvent',dict(type=event,touchPoints=points))
    assert sorted(messages())==sorted([[145,60,100],[145,64,100],[129,60,0],[129,64,0]])
    p.click('#libTab')
    expect(p.locator('#scanUnits')).to_have_text('Leggi unità installate')
    p.keyboard.press('Escape')
    p.select_option('#language','en')
    p.click('#pageEG')
    expect(p.locator('#modName')).to_have_text('Envelope')
    p.set_viewport_size(dict(width=375,height=800))
    for page in ['EG','ARP','DELAY']:
        p.click('#page'+page)
        assert p.locator('#voicePanel').evaluate('el=>el.scrollWidth<=el.clientWidth')
    p.click('#fwTab')
    p.click('#builtIn65')
    expect(p.locator('#fileStatus')).to_contain_text('512')
    expect(p.locator('#dest')).to_have_text('MTXT-1 6.5 · ID 065')
    expect(p.locator('#digest')).to_have_text('1fee5bdbe07fb7df209b5be6a5daf2b2585a6d3a074ba24fc7916fd216a21a3a')
    expect(p.locator('#install')).to_be_disabled()
    assert not messages()
    p.set_input_files('#vsb',dict(name='broken.vsb',mimeType='application/octet-stream',buffer=b'bad'))
    expect(p.locator('#dest')).not_to_contain_text('062')
    expect(p.locator('#install')).to_be_disabled()
    assert not errors,errors
    print('PASS contextual CC, logue mapping, MIDI clock, notes, drag, multitouch, cancellation, IT/EN, mobile')
