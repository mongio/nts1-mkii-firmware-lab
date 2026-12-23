"""Verify the current MTXT-1 files without connecting any device."""
from pathlib import Path
import base64,gzip,hashlib,subprocess,sys,tempfile,re
root=Path(__file__).resolve().parents[2]
src=root/'firmware/mtxt/src'
def run(script,*args):
    subprocess.run([sys.executable,'-B',script,*args],check=True,cwd=root)
def check(test,msg):
    if not test:raise SystemExit(msg)
for line in (root/'SHA256SUMS.txt').read_text().splitlines():
    digest,name=line.split()
    check(hashlib.sha256((root/name).read_bytes()).hexdigest()==digest,name)
vsb,=root.glob('firmware/mtxt/*.vsb')
editor=(root/'web/MTXT-1-Editor.html').read_text()
encoded=re.search(r'id="image066">([^<]+)</script>',editor).group(1)
check(gzip.decompress(base64.b64decode(encoded))==vsb.read_bytes(),'embedded VSB differs')
for doc in root.rglob('*.md'):
    for path in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
        if '://' not in path:check((doc.parent/path).exists(),f'{doc}: {path}')
print('PASS checksums, internal links and embedded firmware',flush=True)
if len(sys.argv)>1:
    original=Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory() as tmp:
        target=Path(tmp)/'rebuild.vsb'
        run(src/'build.py',original,'--out',target)
        check(target.read_bytes()==vsb.read_bytes(),'rebuild differs')
    print('PASS byte-identical rebuild',flush=True)
    if len(sys.argv)>2:
        chrome=Path(sys.argv[2]).resolve()
        for test in sorted(src.glob('test_*.py')):
            name=test.stem[5:]
            extra=[chrome] if name in ('backup','editor','follow') else [vsb] if name in ('arp','core','presets') else []
            run(test,original,*extra)
        for test in ('panel','librarian','load'):run(root/'web/tests'/f'{test}.py',chrome)
