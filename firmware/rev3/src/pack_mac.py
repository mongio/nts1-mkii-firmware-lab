"""Create the Mac package from a locally mounted Korg 1.3 updater. No USB."""
import argparse
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from build_r3 import sha, check, build, ORIGINAL
ROOT = Path(__file__).resolve().parents[1]
FOLDER = 'NTS1-Rev3-Mac'
APP = 'NTS1 Experimental Rev3.app'
VSB = 'Contents/Resources/vsb/NTS-1_digital_kit_mkII_v1_3.vsb'
ORDER = [
    'Contents/MacOS/KORG System Updater',
    'Contents/Resources/kmupdate.icns',
    'Contents/Resources/en.lproj/InfoPlist.strings',
    'Contents/Resources/en.lproj/Localizable.strings',
    'Contents/Resources/Base.lproj/MainMenu.nib',
    'Contents/Resources/Base.lproj/MIDISetup.nib',
    'Contents/Resources/vsb/.gitkeep', VSB,
    'Contents/Info.plist', 'Contents/PkgInfo',
]
def manifest():
    entries = (ROOT/'mac/prepara.zsh').read_text(encoding='utf-8').split("<<'HASHES'\n",1)[1].split('\nHASHES',1)[0]
    return {path:h for h,path in (entry.split('  ',1) for entry in entries.splitlines())}

def pack(source,output):
    expected = manifest()
    bundle = {}
    for key in ORDER:
        item = source/key
        check(not item.is_symlink() and source.resolve() in item.resolve().parents, 'Invalid path')
        if key.endswith('/.gitkeep'):
            data = b''
        else:
            data = item.read_bytes()
        if key==VSB:
            data = build(data)
        check(sha(data)==expected[key], 'Unexpected file '+key)
        bundle[APP+'/'+key] = data
    for name in ['prepara.zsh','LEGGIMI.txt']:
        bundle[name] = (ROOT/'mac'/name).read_bytes()
    with ZipFile(output,'x',ZIP_DEFLATED) as z:
        for name,data in bundle.items():
            entry = ZipInfo(FOLDER+'/'+name)
            entry.create_system = 3
            entry.external_attr = (0o100755 if name.endswith('/KORG System Updater') else 0o100644)<<16
            z.writestr(entry,data,compress_type=ZIP_DEFLATED)
    print(sha(output.read_bytes()),output)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('app',type=Path,help='Path to original 1.3 .app')
    parser.add_argument('--output',type=Path,default=Path(FOLDER+'.zip'))
    args=parser.parse_args()
    pack(args.app,args.output)
