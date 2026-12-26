#!/bin/bash
# [PAS=250] [FIN=9500] bash test/photos.sh NIV:TARME:TSUB ... : captures de vraies parties pour les pages, test/res/photos/pNIV_IMAGE.png
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); s() { echo $((0x$(grep -iE " $1( |\$|	|\.)" "$P/out/symbol.txt" | head -1 | cut -c1-8) & 0xFFFF)); }
mkdir -p "$P/test/res/photos"; export ETAT=$(s etat) JOU=$(s jou) F1707=$(s f1707) REG=$(s reg) TESTDIR="$W/test/res/photos/" PAS=${PAS:-250} FIN=${FIN:-9500}; cd "$P/../outils/bizhawk"
for q in "$@"; do IFS=: read n t u <<< "$q"; sed "s#\./SaveRAM#$W/test/res/photos/sav$n#" "$P/test/cfg.ini" > "$P/test/res/photos/c$n.ini"; NIV=$n TA=$t TS=$u timeout 112 ./EmuHawk.exe --config="$W/test/res/photos/c$n.ini" --lua="$W/test/photos.lua" "$W/kotsujin.bin" >/dev/null 2>&1 & done; wait
