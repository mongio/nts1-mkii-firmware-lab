"""ARM tests for manual HOLD, native key release, CC and EG priority."""
from test_core import *
img,sym=build(Path(sys.argv[1]).read_bytes())
b=board(img,sym)
for t in (1,350,540,730,920,1110,1300):b.timer(t)
b.call('stop4')
def status():
    b.cc(105,75)
    return b.answers.pop()[-1]
def held(*notes):
    assert b.r(G+7)==len(notes)
    assert list(b.m.mem_read(0x2400f564,len(notes)))==list(notes)
for k in (1,2):
    b.key(2,1);b.pot(k,4000);b.timer(1900+600*k);b.key(2,0)
    assert status()==2
b.key(2,1);b.timer(3400)
assert status()==2
b.timer(3640)
assert b.events[-1]==('display',b'HOLD') and status()==3
b.timer(3700);b.key(2,0)
assert status()==3
b.note(57);b.off(57);held(57)
b.note(62);held(62)
b.cc(64,0);held(62)
b.off(62);held()
b.cc(64,64);b.call('key_on',60,91);b.call('key_off',60);held(60)
b.cc(64,63);held()
assert b.events[-1][0:2]==('off',60)
from unicorn import UC_HOOK_MEM_WRITE
writes=[]
b.m.hook_add(UC_HOOK_MEM_WRITE,lambda m,kind,a,size,v,u:writes.append(a),begin=0x240001b8,end=0x240001d7)
for val in (0,63,64,127):
    b.cc(68,val);assert status()==2*(val>=64)
    b.events.clear();b.note(60);b.note(64)
    assert len([e for e in b.events if e[0]=='synth'])==(1 if val>=64 else 2),b.events
    held(60,64);b.off(60);b.off(64);held()
    assert b.r(0x240001c9)==1
assert not writes
b.cc(64,127);b.note(59);b.off(59);b.note(59);held(59)
b.off(59);b.call('start4');held()
assert not status()&1
b.cc(64,127);assert not status()&1
b.call('stop4');b.cc(64,127);b.note(62);b.off(62);b.call('panic4');held()
assert not status()&1
b.cc(64,127);b.note(57);b.off(57)
b.w(0x2400f725,1);b.timer(3800);held();assert not status()&1
b.w(0x2400f725,0)
b.cc(68,0);b.call('init4');assert status()==2
print('PASS EG threshold, A/B priority, keyboard, MIDI, repeated notes, ARP, panic, legato and reset')
# The local route must transmit exactly one on and one off per touch.
for legato in (0,127):
    b.cc(68,legato);b.cc(64,127);b.events.clear()
    for n in (54,57,57):
        b.call('key_on',n,100);b.call('key_off',n);held(n)
    b.cc(64,0);held()
    for evt in ('on','off'):
        assert [x[1] for x in b.events if x[0]==evt]==[54,57,57],b.events
b.key(2,1);b.timer(4300);assert status()&1;b.key(2,0)
b.key(2,1);b.timer(4800);assert not status()&1
assert b.events[-1]==('display',b'OFF ')
b.key(2,0)
print('PASS balanced local TX and second EG long press')
