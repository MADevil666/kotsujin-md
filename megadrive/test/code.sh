#!/bin/bash
# bash test/code.sh : code d'invincibilite au titre, puis 2500 trames sans bouger (a lancer apres mk.sh)
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); s() { echo $((0x$(grep -E " $1( |\$)" "$P/out/symbol.txt" | head -1 | cut -c1-8) & 0xFFFF)); }
sed "s#\./SaveRAM#$W/test/res/savc#" "$P/test/cfg.ini" > "$P/test/res/cfgc.ini"; rm -f "$P/test/res/code.txt"
export ETAT=$(s etat) JOU=$(s jou) F1707=$(s f1707) TESTDIR="$W/test/res/"
cd "$P/../outils/bizhawk"; timeout 100 ./EmuHawk.exe --config="$W/test/res/cfgc.ini" --lua="$W/test/code.lua" "$W/kotsujin.bin" >/dev/null 2>&1; cat "$P/test/res/code.txt"
cd "$P/test/res"; python -c "
from PIL import Image
L=[Image.open(f'code{i}.png').convert('RGB') for i in range(3)]; p=Image.new('RGB',(960,224)); [p.paste(x,(i*320,0)) for i,x in enumerate(L)]; p.save('code.png')"
