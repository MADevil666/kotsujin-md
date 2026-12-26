#!/bin/bash
# bash test/regles.sh : apres COTE=2 bash test/details.sh options et bash test/details.sh fin4 : console rallumee, reglages relus
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); s() { echo $((0x$(grep -E " $1(\.lto_priv\.0)?( |\$)" "$P/out/symbol.txt" | head -1 | cut -c1-8) & 0xFFFF)); }
export ETAT=$(s etat) REG=$(s reg) CAD30=$(s cad30) SIMPLE=$(s simple) SIDE=$(s side) MANIA=$(s mania); cd "$P/../outils/bizhawk"
for q in options2 fin4; do SORTIE="$W/test/res/regles_$q.txt" timeout 60 ./EmuHawk.exe --config="$W/test/res/cfgd_$q.ini" --lua="$W/test/regles.lua" "$W/kotsujin.bin" >/dev/null 2>&1 & done; wait; for q in options2 fin4; do echo "$q : $(cat "$P/test/res/regles_$q.txt")"; done
