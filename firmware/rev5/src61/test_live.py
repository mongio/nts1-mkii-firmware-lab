"""Simulate reads during note and panel activity. Assert write guards stay on."""
from test_remote import *
from test_global import seed
seed()
data=read(9)
b.w(0x2400f5aa,1)
b.w(0x2400f5ab,1)
b.w(0x2400f725,1)
assert request(9,80)==0
for i in range(613):
    b.w(ST+29,6 if i%2 else 0)
    v=q(90+i%32);assert v==data[i],(i,v,data[i])
b.w(ST+29,0)
assert request(0,40)==0
assert q(44)==3
assert request(9,82)==4
assert request(9,81)==4
print('PASS read while playing, alternating pending state and write/load guard')
