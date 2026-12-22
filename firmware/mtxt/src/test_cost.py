"""Unicorn dynamic instruction counts, not clock cycles or CPU load."""
count=0
from test_core import *
from test_arp import UC_HOOK_CODE
img,sym=build(Path(sys.argv[1]).read_bytes())
b=board(img,sym)
def trace(*a):
 global count
 count+=1
b.m.hook_add(UC_HOOK_CODE,trace)
def bench(label,mode,n):
 global count
 b.w(0x7980,mode);b.w(0x7981,1);b.w(0x7982,127);b.w(0x7983,1)
 b.call('glide64',60<<8);b.w(0x7983,0)
 b.call('glide64',n<<8)
 count=0
 for _ in range(100):b.call('glide64',n<<8)
 print(label,count/100)
 assert count/100 < {'OFF':29,'steady':38,'ramp':69}[label]
bench('OFF',0,60);bench('steady',1,60);bench('ramp',1,72)
