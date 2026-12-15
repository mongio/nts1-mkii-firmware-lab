#!/bin/zsh
set -eu
cd -- "${0:A:h}"
app="NTS1 Experimental Rev3.app"
cd -- "$app"
[[ ! -L Contents && -x "Contents/MacOS/KORG System Updater" ]] || exit 1
/usr/bin/shasum -a 256 -c <<'HASHES'
968bc0ea8e317dca515558a88168968665f0d2ed438f24bc4c8a12f8e91327dd  Contents/Info.plist
19be3005c723a63b019ec861ae7747993597902c584081717c37bd25087b0526  Contents/MacOS/KORG System Updater
82502191c9484b04d685374f9879a0066069c49b8acae7a04b01d38d07e8eca0  Contents/PkgInfo
5daff86197787680cb5173b0f877c93de28ea27a2a72d4c389de1f6c1a26a634  Contents/Resources/Base.lproj/MIDISetup.nib
3bc8a98abe01f7002de70c715c8601a6b13d176e8556f0e7430524a348e07e7d  Contents/Resources/Base.lproj/MainMenu.nib
4bb01e31c227c9610385ce839091b08740d9cae79cc8649a2050f5aa89a09fe8  Contents/Resources/en.lproj/InfoPlist.strings
eca42179051652074878c3f94eade4e648df1170b983b4e4c3cd635c922e9392  Contents/Resources/en.lproj/Localizable.strings
ddd1efd95207dd6d04c7667d46c31222b0a19fd4456ad574e10addb5085d80c8  Contents/Resources/kmupdate.icns
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  Contents/Resources/vsb/.gitkeep
31f34b3256f78819a916c5ba447c336c2ae52bfaaec185f08e94768b03ad5102  Contents/Resources/vsb/NTS-1_digital_kit_mkII_v1_3.vsb
HASHES
cd ..
if [[ "${1:-}" == "--check" ]]; then exit 0; fi
if [[ "${1:-}" != "--firma" ]]; then echo "Per la firma locale specifica --firma"; exit 1; fi
/usr/bin/codesign --force --sign - "$app"
/usr/bin/codesign --verify --strict --verbose=2 "$app"
echo "31f34b3256f78819a916c5ba447c336c2ae52bfaaec185f08e94768b03ad5102  $app/Contents/Resources/vsb/NTS-1_digital_kit_mkII_v1_3.vsb" | /usr/bin/shasum -a 256 -c
echo "Firma locale verificata. L’app è chiusa. Nessun aggiornamento avviato."
