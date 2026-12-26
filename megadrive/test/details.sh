#!/bin/bash
# [COTE=0|1|2] bash test/details.sh CAS (options, fin4, fin0, exit) : captures test/res/d_CASCOTE_*.png, planche_d_CASCOTE.png et journal
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); s() { echo $((0x$(grep -E " $1(\.lto_priv\.0)?( |\$)" "$P/out/symbol.txt" | head -1 | cut -c1-8) & 0xFFFF)); }
Q=$1$COTE; export CAS=$1 ETAT=$(s etat) INV=$(s f1707) CAD30=$(s cad30) SIMPLE=$(s simple) MANIA=$(s mania) MESSAGE=$(s message) CLIGN=$(s clign) RANG=$(s rang) TESTDIR="$W/test/res/"
rm -f "$P"/test/res/d_${Q}_*.png; sed "s#\./SaveRAM#$W/test/res/savd$Q#" "$P/test/cfg.ini" > "$P/test/res/cfgd_$Q.ini"
cd "$P/../outils/bizhawk"; timeout 110 ./EmuHawk.exe --config="$W/test/res/cfgd_$Q.ini" --lua="$W/test/details.lua" "$W/kotsujin.bin" >/dev/null 2>&1; cat "$P/test/res/det_$Q.txt"; cd "$P/test/res"; python -c "
from PIL import Image; import glob
L=[Image.open(f).convert('RGB') for f in sorted(glob.glob('d_${Q}_*.png'))]; w,h=L[0].size; p=Image.new('RGB',(4*w,-(-len(L)//4)*h)); [p.paste(x,((i%4)*w,(i//4)*h)) for i,x in enumerate(L)]; p.save('planche_d_$Q.png'); print(p.size)"
