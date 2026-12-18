"""6.1 RC2 direct edits through the actual ARM short-message dispatcher."""
from test5 import board,build,Path,sys,ST
img,sym=build(Path(sys.argv[1]).read_bytes())
b=board(img,sym)
def get(n):
    b.cc(105,n)
    msg=b.answers.pop()
    assert msg[:5]==bytes([176,111,n,176,112])
    return msg[-1]
def write(n,v):
    b.cc(104,116)
    b.cc(104,n)
    b.cc(106,v)
assert get(79)==2  # startup
for t in (1,350,540,730,920,1110,1300):b.timer(t)
for page in range(5):
    b.w(ST-8,page)
    assert get(79)==61
    for field,value in [(1,63+page),(32,1+page),(35,20-page),(34,5),(33,90-page),(37,1),(36,2)]:
        write(field,value)
        assert get(field)==value and get(78)==page
    assert get(32)==1+page and get(35)==20-page and get(33)==90-page
    b.cc(106,0)
    assert get(36)==2
    b.w(0x2400f725,1)
    assert get(79)==1
    write(1,99)
    assert get(1)==63+page
    b.w(0x2400f725,0)
for page in [5,6]:
    b.w(ST-8,page)
    assert get(79)==2
    write(1,101)
    assert get(1)==67
b.w(ST-8,0)
b.cc(104,116);b.cc(104,1)
assert get(77)==61
b.cc(106,93)
assert get(1)==67
for field,v in [(32,26),(35,66),(37,8),(36,4),(33,101),(3,101)]:
    before=get(field)
    write(field,v)
    assert get(field)==before
print('PASS normal, ARP1/2, SEQ1/2, playback, LP/SP, interrupted and invalid edits')
