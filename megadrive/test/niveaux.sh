#!/bin/bash
# bash test/niveaux.sh [IMAGES] : les 7 niveaux dans la ROM, 7 BizHawk a la fois ; vitesse, et score / hasard compares aux references nivN (1, 3, 5, 6 : memes touches)
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); export LIMITE=${1:-3500} TESTDIR="$W/test/res/"; mkdir -p "$P/test/res"
export ETAT=$((0x$(grep -E " etat" "$P/out/symbol.txt" | head -1 | cut -c1-8) & 0xFFFF)); cd "$P/../outils/bizhawk"
for n in ${NIVS:-1 2 3 4 5 6 7}; do
  sed "s#\./SaveRAM#$W/test/res/sav$n#" "$P/test/cfg.ini" > "$P/test/res/cfg$n.ini"
  g=$(cd "$P/../oracle"; python -c "
from reference import Ref; import os,sys
o=0
if not os.path.exists('ref/niv$n.pkl'): print(2225564115); sys.exit()
from reference import PLAGES; b=Ref('niv$n')[0]
for q,a,k in PLAGES:
    if q=='c' and a<=0xC51A<a+k: print(int.from_bytes(b[o+0xC51A-a:o+0xC51E-a],'little'))
    o+=k")
  NIV=$n GRAINE=$g timeout 110 ./EmuHawk.exe --config="$W/test/res/cfg$n.ini" --lua="$W/test/niveau.lua" "$W/kotsujin.bin" >/dev/null 2>&1 &
done; wait; cd "$P"; python test/niveaux.py
