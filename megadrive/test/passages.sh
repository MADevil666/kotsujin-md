#!/bin/bash
# bash test/passages.sh [cas...] : images test/res/pas/pN_TRAME.png, puis les images suspectes (seules de leur espece)
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); s() { echo $((0x$(grep -E " $1( |\$)" "$P/out/symbol.txt" | head -1 | cut -c1-8) & 0xFFFF)); }
mkdir -p "$P/test/res/pas"; rm -f "$P"/test/res/pas/p*.png; export ETAT=$(s etat) JOU=$(s jou) TESTDIR="$W/test/res/pas/"; cd "$P/../outils/bizhawk"
for q in ${@:-1 2 3 4}; do sed "s#\./SaveRAM#$W/test/res/pas/sav$q#" "$P/test/cfg.ini" > "$P/test/res/pas/c$q.ini"; CAS=$q timeout 110 ./EmuHawk.exe --config="$W/test/res/pas/c$q.ini" --lua="$W/test/passages.lua" "${ROM:-$W/kotsujin.bin}" >/dev/null 2>&1 & done; wait
cd "$P/test/res/pas"; cat p?.txt; python "$P/test/passages.py"
