#!/bin/zsh
# Compile from a user-supplied Korg 1.03 VSB, in a separate Python environment.
set -eu
cd "${0:A:h}"
input=${1:-}
if [[ -z "$input" ]]; then
  input=$(osascript -e 'POSIX path of (choose file with prompt "Seleziona il VSB Korg originale 1.03 per NTS-1 mkII")')
fi
out="$HOME/Downloads/MTXT-1-v6.2-rc2.vsb"
if [[ -e "$out" ]]; then
  echo "Esiste già $out. Spostalo prima di continuare."
  exit 1
fi
python3 -c 'import hashlib,sys;sys.exit(0 if hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest()=="f49601e5addacbeab2ef9741dff6640d4914fefb5fd200115ddee761d276c1fd" else "VSB originale non riconosciuto")' "$input"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 -m venv "$tmp/env"
"$tmp/env/bin/python" -m pip install pyelftools ziglang==0.13.0
"$tmp/env/bin/python" build5.py "$input" --out "$tmp/mtxt.vsb"
echo "01c289ebeb345fae88859be89815f7407675974523a2ac114d6e7181617ae225  $tmp/mtxt.vsb" | shasum -a 256 -c -
cp -n "$tmp/mtxt.vsb" "$out"
echo "VSB verificato in $out. Nessun aggiornamento avviato."
