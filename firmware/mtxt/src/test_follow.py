"""Playwright + ARM integration. Simulates only USB and the hardware peripherals."""
from test_core import board,build,Path,sys
from playwright.sync_api import sync_playwright,expect
root=Path(__file__).resolve().parents[3]
img,sym=build(Path(sys.argv[1]).read_bytes())
from test_core import Board,BASE,ST,UC_HOOK_CODE,UC_ARM_REG_R0
# Keep the real mode getter, including its page stack.
mock=Board.mock
def native(self,m,pc,size,user):
    if pc!=BASE+0x1a1f0:mock(self,m,pc,size,user)
Board.mock=native
b=board(img,sym)
b.m.mem_map(0xc0000000,0x1000000)
calls=[]
def trace(m,pc,size,user):
    calls.append((pc-BASE,m.reg_read(UC_ARM_REG_R0),m.reg_read(UC_ARM_REG_R0+1)))
for addr in (0x1a168,0x19750,0x59e74):
    b.m.hook_add(UC_HOOK_CODE,trace,begin=BASE+addr,end=BASE+addr)
for t in (1,350,540,730,920,1110,1300):b.timer(t)
def send(msg):
    for i in range(0,len(msg),3):
        b.cc(*msg[i+1:i+3])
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
    window.drain=()=>chain;
    tx.send=msg=>{chain=chain.then(async()=>{for(const data of await arm(msg))rx.onmidimessage({data})})};
    Object.defineProperty(navigator,'requestMIDIAccess',{value:async()=>({inputs:new Map([['i',rx]]),outputs:new Map([['o',tx]])})});
    """)
    p.goto((root/'web/MTXT-1-Editor.html').as_uri())
    p.set_default_timeout(3000)
    print(errors)
    p.click('#connect')
    p.select_option('#portIn','i');p.select_option('#portOut','o')
    expect(p.locator('#fwBadge')).to_contain_text('6.3 · ID 063')
    t=1500
    def tick():
        global t
        p.evaluate('drain()')
        t+=16
        b.timer(t)
    def pots(a,bid):
        calls.clear()
        b.pot(1,6400+t);b.pot(2,7400+t)
        ids=[r>>8 for pc,r,v in calls if pc==0x59e74]
        assert ids==[a,bid],(ids,a,bid)
    def move(n):
        p.locator('#rotors .dial').nth(n).press('ArrowUp')
        tick()
    for name,mode,led,idx in [('OSC',1,3,1),('FILTER',3,18,13),('EG',2,10,7),
                              ('MOD',4,130,19),('DELAY',5,6,24),('REVERB',6,34,29)]:
        calls.clear()
        p.click('#page'+name);tick()
        assert (0x1a168,mode,1) in calls and (0x19750,led,1) in calls,calls
        move(1)
        assert b.events[-1][1].startswith(b'A'),b.events[-2:]
        move(2)
        assert b.events[-1][1].startswith(b'b'),b.events[-2:]
        pots(idx,idx+1)
        if mode<=3:
            p.click('#secondLayer');tick()
            pots(idx+2,idx+3)
            move(2)
            if mode in (1,3):
                assert b.events[-1][1] in (b'S  2',b'd  2'),b.events[-1]
            p.click('#mainLayer');tick()
            pots(idx,idx+1)
        if mode in (5,6):
            p.click('#balanced');tick()
            assert b.events[-1][1]==b'bALn'
            pots(idx,idx+2)
    b.key(2,1);b.key(2,0);tick()
    pots(7,8)
    for page in [1,2,3,4,5,6]:
        b.w(ST-8,page)
        calls.clear()
        before=bytes(b.m.mem_read(0x2400f6e0,32))
        p.click('#pageFILTER');tick();move(1);move(2)
        assert before==bytes(b.m.mem_read(0x2400f6e0,32))
        assert b.r(ST-8)&7==page and not any(pc==0x1a168 for pc,r,v in calls)
    b.w(ST-8,0)
    calls.clear()
    b.cc(111,126);b.timer(t+4)
    b.cc(111,9);b.timer(t+8)
    b.cc(112,117);tick()
    assert b.events[-1]==('display',b'b117')
    calls.clear()
    b.cc(111,126);b.cc(111,4)
    for _ in range(4):tick()
    b.cc(112,40);tick()
    assert not any(pc==0x1a168 for pc,r,v in calls)
    for field in [5,4,0,2]:
        b.cc(111,126);b.cc(111,field);b.cc(112,76)
    tick()
    assert [r for pc,r,v in calls if pc==0x1a168]==[2]
    b.cc(111,126);b.cc(111,1);b.cc(112,0);b.cc(105,79)
    assert b.answers.pop()[-1]==61
    tick()
    assert b.call(BASE+0x1a1f0)==2
    assert not errors,errors
    print('PASS six editor sections, LED calls, value overlays, physical A/B, secondary controls and protected pages')
