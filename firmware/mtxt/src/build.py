"""Reproducible, offline MTXT-1 v6.6 preset builder. Requires the exact original VSB and base."""
import sys, tempfile, subprocess, argparse, struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'base'))
import relocate as prev
from relocate import move, branch, decode_branch, check, sha, sum16, BASE, PAGE
DEFAULT='0,2,3,7,9'
START=0x5b880
STORAGE_TASK=0x5fc80

def compile_patch(user):
    source=HERE/'arp.c'
    offsets=[int(n) for n in user.split(',')]
    check(offsets==sorted(set(offsets)) and offsets[0]==0 and offsets[-1]<=11,'USER needs distinct ascending semitones starting on 0, maximum 11')
    data=','.join(map(str,[len(offsets)]+offsets))
    with tempfile.TemporaryDirectory() as tmp:
        zig=[sys.executable,'-m','ziglang']
        subprocess.run(zig+['cc','-target','thumb-freestanding-eabi','-mcpu=cortex_m7',
            '-mfloat-abi=soft','-Oz','-std=c11','-ffreestanding','-fno-stack-protector',
            '-fno-builtin','-Wall','-Werror',f'-DDISPATCH={move(0x1b794)}','-DUSER_SCALE='+data,
            '-c',str(source),'-o','arp.o'],cwd=tmp,check=True)
        subprocess.run(zig+['ld.lld','-T',str(HERE/'arp.ld'),'arp.o','-o','arp.elf'],cwd=tmp,check=True)
        with open(Path(tmp)/'arp.elf','rb') as f:
            elf=ELFFile(f)
            sec=elf.get_section_by_name('.patch')
            check(sec['sh_addr']==BASE+START and elf['e_machine']=='EM_ARM','ELF')
            check(all(s.name=='.patch' or not (s['sh_flags']&2 and s['sh_size']) for s in elf.iter_sections()),'Unexpected allocated section')
            syms={s.name:s['st_value']-BASE-1 for s in elf.get_section_by_name('.symtab').iter_symbols() if s['st_info']['type']=='STT_FUNC'}
            return sec.data(),syms

def build(raw,user=DEFAULT):
    r3=prev.build(raw)[256:]
    rom=bytearray(r3)
    blob,sym=compile_patch(user)
    check(START+len(blob)<=3*PAGE and all(b==255 for b in r3[START:START+len(blob)]),'flash collision')
    writes={}
    def write(p,b):
        check(PAGE<=p and p+len(b)<=3*PAGE and not any(i in writes for i in range(p,p+len(b))),'write '+hex(p))
        writes.update(enumerate(b,p))
        rom[p:p+len(b)]=b
    def jump(p,dst,link=False):
        if isinstance(dst,str):dst=sym[dst]
        write(p,branch(p,dst,link))
        check(decode_branch(rom,p)==(dst,link),'branch')
    def hook(src,old,name,link=True):
        p=move(src)
        check(decode_branch(r3,p)==(move(old),link),'call '+hex(p))
        jump(p,name,link)
    def ptr(at,old,name):
        check(prev.u32(rom,at)==BASE+old+1,'pointer')
        write(at,struct.pack('<I',BASE+sym[name]+1))
    write(START,blob)
    for at in (0x4f708,0x4f7b8):
        check(r3[at:at+8]==bytes.fromhex('aff30080')*2,'ITCM padding')
        write(at,bytes(8))
    for at,name,expected in [(0x52f10,'capture64','6949b1f8d22091f8e530'),
                             (0x53020,'pitch64','b0f8d6300398fdeee77a1844')]:
        check(r3[at:at+len(expected)//2]==bytes.fromhex(expected),'DSP hook')
        write(at,bytes.fromhex("dff800f0")+struct.pack("<I",BASE+sym[name]+1))
    # Relocate the stock Global loop, retaining the native exit, save,
    # cancel and calibration. Replace only its fixed-size label lookup.
    origin=0x1a444
    menu=0x5fe00
    loop=bytearray(r3[origin:0x1a578])
    check(r3[menu:menu+len(loop)]==b'\xff'*len(loop),'Global space')
    for site,target in [(0x1a454,0x1a244),(0x1a466,0x196c8),(0x1a474,0x196c8),
        (0x1a480,0x1a2b0),(0x1a4a2,0x196c8),(0x1a4a8,0x20960),
        (0x1a4d2,0x1a32c),(0x1a4f2,0x196c8),(0x1a4fe,0x19920),(0x1a506,0x19f68)]:
        check(decode_branch(r3,site)==(target,True),'Global call')
        i=site-origin
        loop[i:i+4]=branch(menu+i,target,True)
    i=0x1a50a-origin
    loop[i:i+10]=b'\x30\x46'+branch(menu+i+2,sym['draw60'],True)+branch(menu+i+6,menu+0x1a554-origin,False)
    check(menu+len(loop)<=3*PAGE-64,'revision marker collision')
    write(menu,loop)
    hook(0x248e2,origin,menu)
    hook(0x20a68,0x1a5d0,'type60',False)
    hook(0x20aea,0x1a63c,'pot60',False)
    # Copy the key-release loop including both literal addresses. Every
    # incoming call is already located in the Rev 3 mirror.
    copy=0x5fc00
    check(START+len(blob)<=copy and r3[copy:copy+104]==b'\xff'*104,'release space')
    loop=bytearray(r3[0x17b38:0x17ba0])
    for site,old,new in [(0x17b3e,0x1a1f0,0x1a1f0),(0x17b7e,0x1cfd8,sym['key_off'])]:
        check(decode_branch(r3,site)==(old,True),'release call')
        i=site-0x17b38
        loop[i:i+4]=branch(copy+i,new,True)
    write(copy,loop)
    # Relocate the storage task and its launcher together. Keep the same
    # stack, priority, event mask, timeout, save and termination paths.
    base=STORAGE_TASK
    check(r3[base:base+0x110]==b'\xff'*0x110,'task space')
    task=bytearray(r3[0x1c600:0x1c710])
    task[0xa4:0xd0]=bytes(0x2c) # separate init routine remains in place
    for offset,target in [(0x18,0xbb00),(0x44,0xb7cc),(0x60,0x1ae80),(0x90,0xb82c),(0xee,0xb6f0)]:
        check(decode_branch(r3,0x1c600+offset)==(target,offset!=0x44),'task call')
        task[offset:offset+4]=branch(base+offset,sym['wait55'] if offset==0x18 else target,offset!=0x44)
    check(prev.u32(task,0x10c)==BASE+0x1c601,'task entry')
    struct.pack_into('<I',task,0x10c,BASE+base+1)
    write(base,task)
    hook(0x249e8,0x1c6d0,base+0xd0)
    for p in (0x17d28,0x17e36,0x17f10,0x17f62,0x181de,0x1826a):
        hook(p,0x17b38,copy)
    for p in (0x1808a,0x1813e):
        hook(p,0x1cf3c,'start4')
    for src,old,name in [
        (0x24954,0x1ce68,'init4'),(0x17f88,0x1b794,'panel'),
        (0x1ab72,0x1d09c,'scale4'),(0x1bcb6,0x1d09c,'scale4'),
        (0x18c16,0x1d050,'scale_label'),(0x182aa,0x1cfc0,'key_on'),
        (0x182c0,0x1cfd8,'key_off'),(0x182f8,0x1cfd8,'key_off'),
        (0x180ee,0x1cf60,'stop4'),(0x1811e,0x1cf60,'stop4'),
        (0x1603e,0x1cff4,'panic4'),(0x1de4c,0x1cff4,'panic4')]:
        hook(src,old,name)
    hook(0x17c7c,0x1959c,"egLong")
    # Apply long presses at the threshold. Release handles short clicks.
    for site in (0x17d6a,0x17e52):
        check(decode_branch(r3,move(site))==(move(0x1cf8c),True),'latch call')
        jump(move(site),'long5',True)
    check(r3[move(0x18112):move(0x18112)+4]==bytes.fromhex('13f0d80f'),'release TST')
    jump(move(0x18112),'release_hook',True)
    ptr(0x5479c,0x19be0,'led_tick')
    hook(0x180d2,0x199bc,'finish_release')
    # Also suppress short press on release if the timer jumped over 400 ms.
    write(move(0x17e5e),bytes.fromhex('43f06003'))
    write(move(0x17e6c),bytes.fromhex('00bf00bf')) # keep new latch label
    hook(0x18b28,0x1cfec,'midi_on',False)
    hook(0x18b1a,0x1cff0,'midi_off',False)
    ptr(0x54874,0x1cfec,'midi_on')
    ptr(0x54774,0x1cff0,'midi_off')
    ptr(0x54a8c,0x1cff4,'panic4')
    for p in (0x1c94c,0x1cad8,0x1cbb8):hook(p,0x3bde4,'gate')
    # Preserve the selected pattern's absolute index in r12. Leave the Korg
    # counters, phase updates, TBB and gate timing in place. RAND uses length.
    check(r3[move(0x1c8a2):move(0x1c8a2)+4]==bytes.fromhex('94f80290'),'length load')
    jump(move(0x1c8a2),'length_hook',True)
    jump(move(0x1c9c4),'max_hook',True)
    # DIV used ceil(length/2) as a zero-based center, emitting index length.
    # Start on floor((length-1)/2) instead, keeping the parity flags.
    write(move(0x1ca42),bytes.fromhex('a9f10101'))
    write(move(0x1ca4a),bytes.fromhex('4fea5101'))
    write(move(0x1cb98),bytes.fromhex('84460020')) # mov r12,r0; movs r0,#0
    jump(move(0x1cb9c),move(0x1cba6))
    jump(move(0x1cbc0),move(0x1ca7c))
    write(move(0x1ca86),bytes.fromhex('60460399049a')+bytes.fromhex('00bf')*8)
    hook(0x1ca9c,0x3bb0c,'play4')
    # CC117 patterns, CC118 mode/scale, ARP state via SysEx only
    for p,old,new in [(0x4411e,9,11),(0x487d0,9,11),(0x44124,5,23),
                      (0x487e4,5,23),
                      (0x4880c,2,3)]:
        check(struct.unpack_from('<H',r3,p)[0]==old,'descriptor '+hex(p))
        write(p,struct.pack('<H',new))
    write(move(0x1bcca),bytes.fromhex('e0b2')) # uxtb r0,r4
    jump(move(0x1bccc),'control4',True)
    jump(move(0x1bcd0),move(0x1b8b8))
    for site,name in [(0x17bb0,'timer5'),(0x17ebc,'button5'),(0x18318,'encoder5'),(0x18554,'pot5')]:
        jump(move(site),name)
    jump(move(0x1c902),'period_hook',True)
    jump(move(0x1c9e8),'step_hook',True)
    check(r3[0x4c5fc:0x4c600]==bytes.fromhex("b02bd3d1") and r3[0x4c77c:0x4c784]==bytes.fromhex("aff30080"*2),"ITCM PC dispatch")
    jump(0x4c5fc,0x4c77c)
    write(0x4c77c,bytes.fromhex("dff800f0")+struct.pack("<I",BASE+sym["dispatch59"]+1))
    check(r3[0x4e472:0x4e482]==bytes.fromhex("5f2ab2d8262c00f0f6811cd9272ca7d1"),"CC dispatch")
    for n in (64,68):
        check(r3[0x4413c+2*n:0x4413e+2*n]==b'\xff'*2,'live CC collision')
    write(0x4e472,bytes.fromhex("00bfdff800f0")+struct.pack("<I",BASE+sym["unmapped63"]+1))
    check(r3[0x4c3dc:0x4c3e6]==bytes.fromhex('f72e1fd9aa4f97f8a650'),'USB realtime')
    write(0x4c3dc,bytes.fromhex("dff800f0")+struct.pack("<I",BASE+sym["real65"]+1))
    check(r3[0x4c420:0x4c428]==bytes.fromhex('9c4b1b78002bc3d1'),'USB RX')
    write(0x4c420,bytes.fromhex("dff800f0")+struct.pack("<I",BASE+sym["stream65"]+1))
    for it in (0x4a60,0x4ad0,0x4af0):
        at=0x47d88+it
        check(r3[at:at+12]==bytes.fromhex('aff30080')*3,'ITCM reserved')
        write(at,bytes(12))
    hook(0x185fe,0x1b794,'knob65',False)
    # 6.6 state, CPU guard, RPN and CC121. All gaps follow a branch or literal.
    IT=0x47d88
    for it in (0x5898,0x58a8,0x58b8,0x58e8):
        check(r3[IT+it:IT+it+12]==bytes.fromhex('aff30080')*3,'ITCM state')
        write(IT+it,bytes(12))
    # Audio loop wait. One gap holds the long jump to the wrapper.
    check(decode_branch(r3,IT+0xabe2)==(IT+0xc970,True),'audio wait')
    check(r3[IT+0xa73c:IT+0xa748]==bytes.fromhex('aff30080')*3,'ITCM veneer')
    write(IT+0xa73c,bytes.fromhex('dff800f0')+struct.pack('<I',BASE+sym['wait66']+1))
    jump(IT+0xabe2,IT+0xa73c,True)
    for it,old in ((0xc9d8,0x2a038),(0xca20,0x26090),(0xcbf8,0x27ed8)):
        check(r3[IT+it:IT+it+4]==bytes.fromhex('5ff800f0'),'effect veneer')
        ptr(IT+it+4,old,'fx66')
    for cc,old,name in ((98,0x6895,'nrpnhook66'),(99,0x68c1,'nrpnhook66'),(100,0x6633,'rpnhook66'),(101,0x6633,'rpnhook66'),(121,0x664b,'resethook66')):
        at=IT+0x6660+4*(cc-96)
        check(prev.u32(rom,at)==old,'CC table')
        write(at,struct.pack('<I',BASE+sym[name]+1))
    # Remove the stock scrolling title without touching boot code or USB strings.
    check(r3[0x442d8:0x442e2]==b'NTS-1 NTS\x00','Unexpected title')
    write(0x442d8,b' '*9)
    for site in [0x5aa4c,0x5aafa]:
        check(decode_branch(r3,site)==(0x1f290,True),'seq tick')
        jump(site,'seq_tick',True)
    p=prev.BALANCE
    write(p,struct.pack('<H',(struct.unpack_from('<H',rom,p)[0]-sum16(rom))&65535))
    check(sum16(rom)==0 and len(rom)==4*PAGE,'checksum')
    result=raw[:256]+rom
    check(result[:256+PAGE]==raw[:256+PAGE] and result[256+3*PAGE:]==raw[256+3*PAGE:],'protected sectors')
    sys.path.insert(0,str(HERE.parents[1]/'tools'))
    from stamp_revision import stamp
    return stamp(result,66),sym

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('original',type=Path)
    a.add_argument('--user',default=DEFAULT)
    a.add_argument('--out',required=True,type=Path)
    args=a.parse_args()
    image,_=build(args.original.read_bytes(),args.user)
    with args.out.open('xb') as f:f.write(image)
    print(sha(image),args.out)

