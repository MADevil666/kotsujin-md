#!/bin/bash
# bash test/titre.sh : titre, reglages, pause, CONTINUE ?, GAME OVER, demos ; captures test/res/t*.png et planche_t.png
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); s() { echo $((0x$(grep -E " $1( |\$)" "$P/out/symbol.txt" | head -1 | cut -c1-8) & 0xFFFF)); }
export ETAT=$(s etat) JOU=$(s jou) F1708=$(s f1708) TESTDIR="$W/test/res/"; rm -f "$P"/test/res/t[0-9]*.png; sed "s#\./SaveRAM#$W/test/res/savt#" "$P/test/cfg.ini" > "$P/test/res/cfgt.ini"
cd "$P/../outils/bizhawk"; timeout 110 ./EmuHawk.exe --config="$W/test/res/cfgt.ini" --lua="$W/test/titre.lua" "$W/kotsujin.bin" >/dev/null 2>&1; cat "$P/test/res/titre.txt"; cd "$P/test/res"; python -c "
from PIL import Image; import glob
L=[Image.open(f).convert('RGB') for f in sorted(glob.glob('t[0-9]*.png'))]; w,h=L[0].size; p=Image.new('RGB',(4*w,-(-len(L)//4)*h)); [p.paste(x,((i%4)*w,(i//4)*h)) for i,x in enumerate(L)]; p.save('planche_t.png'); print(p.size)"
