#!/bin/bash
# bash test/intro.sh : ouverture entiere ; film_faux doit rester a 0 (sinon film_suit retire les mauvais sprites et les vaisseaux clignotent) et aucun sprite ne doit etre perdu
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); s() { echo $((0x$(grep -aE " $1([.]lto[^ ]*)?( |\$)" "$P/out/symbol.txt" | head -1 | cut -c1-8) & 0xFFFF)); }
mkdir -p "$P/test/res/intro"; export TESTDIR="$W/test/res/intro/" ETAT=$(s etat) FF=$(s film_faux) NOM=n; sed "s#\./SaveRAM#$W/test/res/intro/sav#" "$P/test/cfg.ini" > "$P/test/res/intro/cfg.ini"
cd "$P/../outils/bizhawk"; timeout 90 ./EmuHawk.exe --config="$W/test/res/intro/cfg.ini" --lua="$W/test/intro.lua" "${ROM:-$W/kotsujin.bin}" >/dev/null 2>&1
awk '$4>0{p++} $3>m{m=$3} {f=$8} END{print NR" images, avec sprites perdus "p+0", sprites max "m", tables imprevues "f+0}' "$P/test/res/intro/intro_n.txt"
