"""Exercise the actual USB byte entry, including rejected frames and native routing."""
from test_core import *
from test_arp import IT
img,sym=build(Path(sys.argv[1]).read_bytes())
b=board(img,sym)
for t in (1,350,540,730,920,1110,1300):b.timer(t)
b.call('stop4')
def frame(op,v,ch=0):
 return [240,125,77,84,88,1,ch,op,v,1^ch^op^v,247]
for n in (80,81,85,104,105,106,111,112):
 for v in range(128):b.wire([176,n,v])
assert not b.answers and not b.r(0x7980) and not b.r(0x7981)
assert not b.r(ST+30) and not b.r(ST+29) and not b.r(G+6)
b.wire([176,5,109,176,65,127])
assert b.r(0x7982)==109 and b.r(0x7980)==1
p=frame(1,77)
for i in range(2,10):
 bad=p.copy();bad[i]^=1;b.wire(bad)
for bad in [frame(1,77,1),p[:-2]+[247],p[:-1]+[0,247],p[:6]+[176,65,0,247]]:
 b.wire(bad)
assert not b.answers
b.wire(p[:6]+[248]+p[6:])
assert len(b.answers)==1 and b.answers.pop()[-1]==66
b.wire(b.packets[-1]);assert not b.answers
b.wire(frame(5,0));assert b.r(0x7980)==0
b.wire(frame(5,127));assert b.r(0x7980)==2
b.wire(frame(8,1));b.timer(1420);b.wire([250])
assert b.r(ST+29)!=94
# Confirm Korg manufacturer byte reaches native decoder with unchanged port.
seen=[]
def native(m,pc,size,user):
 seen.append((m.reg_read(UC_ARM_REG_R0),m.reg_read(UC_ARM_REG_R0+1)))
 m.reg_write(UC_ARM_REG_PC,m.reg_read(UC_ARM_REG_LR))
b.m.hook_add(UC_HOOK_CODE,native,begin=0x54830-IT,end=0x54830-IT)
b.wire([240,66,48,0,1,115,14,247])
assert seen==[(1,x) for x in [66,48,0,1,115,14,247]],seen
print('PASS USB SysEx, interleaved clock, XOR check, echoes, wrong channel, native Korg routing, retired CCs')
# Execute the unmocked native USB-MIDI packetizer up to the device TX ring.
from test_arp import UC_ARM_REG_C1_C0_2
tx=Board(img,sym)
tx.m.reg_write(UC_ARM_REG_C1_C0_2,0xf<<20)
for a in [0x2400e04d,0x2400e04a]:tx.w(a,1)
tx.sx(1,77)
assert bytes(tx.m.mem_read(0x20006390+20,16))==bytes.fromhex('04f07d4d 04545841 04004d42 064ef700')
print('PASS native USB packetizer and four MIDI event packets for ID 066')
