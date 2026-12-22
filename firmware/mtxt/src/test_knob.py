"""Native pot callback through the parameter dispatcher. Observe PROG writes."""
from test_core import *
orig=Board.mock
def native(self,m,pc,size,user):
    if pc!=BASE+0x1a1f0:orig(self,m,pc,size,user)
Board.mock=native
img,sym=build(Path(sys.argv[1]).read_bytes())
b=board(img,sym);m=b.m
m.mem_map(0xc0000000,0x1000000)
for t in (1,350,540,730,920,1110,1300):b.timer(t)
b.call('stop4')
b.key(1,1);b.key(1,0)
def mode(n):m.mem_write(0x240001b8+24,bytes([77,84,1,1+4*n]))
def target(y):m.mem_write(0x200042f6,y.to_bytes(2,'little'))
def value():return int.from_bytes(m.mem_read(0x200042f6,2),'little')
def sweep(*xs):
 out=[]
 for x in xs:
    b.pot(1,16*x)
    out.append(value())
 return out
mode(0);assert sweep(100,200)==[100,200]
mode(1);target(800);assert sweep(210,600,820,830,910)==[800,800,819,829,909]
target(400);assert sweep(700,300,200)==[400,300,200]
mode(2);target(800);assert sweep(210,400,700,1023,500,0)==[803,854,935,1023,500,0]
# Re-arm on same-page remote edit and cover B independently.
b.pot(2,1600);target(500)
assert sweep(32)[0] in range(515,519)
mode(1);m.mem_write(0x200042f8,(700).to_bytes(2,'little'))
b.pot(2,3200)
assert int.from_bytes(m.mem_read(0x200042f8,2),'little')==700
b.pot(2,12800)
assert int.from_bytes(m.mem_read(0x200042f8,2),'little')==799
b.w(ST-8,7);b.w(0x7982,30);b.pot(2,11840);assert b.r(0x7982)==30
b.pot(2,1600);assert b.r(0x7982)==12
b.w(ST-8,2);b.w(ST-4,20);b.pot(1,8000);assert b.r(ST-4)==20
b.pot(1,15000);assert b.r(ST-4)==23
print('PASS native Jump, Catch both ways, independent A/B, Soft, endpoints, remote edits, glide and swing')
