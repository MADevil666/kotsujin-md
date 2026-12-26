#!/bin/bash
# bash test/classe.sh : classement et saisie du nom, 4 cas en parallele ; captures test/res/k*.png et planche_kN.png
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); s() { echo $((0x$(grep -E " $1( |\$)" "$P/out/symbol.txt" | head -1 | cut -c1-8) & 0xFFFF)); }
export ETAT=$(s etat) JOU=$(s jou) F1708=$(s f1708) F1707=$(s f1707) SCORES=$(s scores) NIVEAU=$(s niveau) TESTDIR="$W/test/res/"; rm -f "$P"/test/res/k[0-9]*.png "$P"/test/res/classe*.txt; cd "$P/../outils/bizhawk"
for q in ${CAS_L:-1 2 3 4}; do sed "s#\./SaveRAM#$W/test/res/savk$q#" "$P/test/cfg.ini" > "$P/test/res/cfgk$q.ini"; CAS=$q FIN=$((q==4?7:6)) timeout 110 ./EmuHawk.exe --config="$W/test/res/cfgk$q.ini" --lua="$W/test/classe.lua" "$W/kotsujin.bin" >/dev/null 2>&1 & done; wait
cd "$P/test/res"; cat classe[1-4].txt; python -c "
from PIL import Image; import glob
for q in '1234':
    L=[Image.open(f).convert('RGB') for f in sorted(glob.glob(f'k{q}*.png'))]
    if not L: continue
    w,h=L[0].size; p=Image.new('RGB',(4*w,-(-len(L)//4)*h)); [p.paste(x,((i%4)*w,(i//4)*h)) for i,x in enumerate(L)]; p.save(f'planche_k{q}.png')"
