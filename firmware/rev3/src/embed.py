"""Refresh the standalone HTML after changing the BPS or packaging scripts."""
import base64
import json
from pathlib import Path
from pack_mac import manifest, ROOT
from build_r3 import sha

def encode(b):
    return base64.b64encode(b).decode('ascii')

page = ROOT/'NTS1-Lab.html'
patch = (ROOT/'NTS1-Rev3-vsb.bps').read_bytes()
assets = dict(patch=encode(patch),bpsSha=sha(patch),hashes=manifest(),
              mac={name:encode((ROOT/'mac'/name).read_bytes()) for name in ['prepara.zsh','LEGGIMI.txt']},
              zipSha="fd4b121a713486eaf3f15eed0157888be075d45b12f4ceb316141a4cb7db98e8")
lines = page.read_text(encoding='utf-8').splitlines()
slot, = [i for i,line in enumerate(lines) if line.startswith('const assets = ') and line.endswith('// EMBED')]
lines[slot] = 'const assets = '+json.dumps(assets,separators=(',',':'))+'; // EMBED'
page.write_text('\n'.join(lines)+'\n',encoding='utf-8')
