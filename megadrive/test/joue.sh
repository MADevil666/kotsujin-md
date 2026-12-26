#!/bin/bash
# bash test/joue.sh : appuie sur START et joue 2600 trames (a lancer apres essai.sh, qui prepare test/res/cfg.ini)
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P")
export ETAT=$((0x$(grep -E " etat" "$P/out/symbol.txt" | head -1 | cut -c1-8) & 0xFFFF)) TESTDIR="$W/test/res/"
cd "$P/../outils/bizhawk"; timeout 80 ./EmuHawk.exe --config="$W/test/res/cfg.ini" --lua="$W/test/joue.lua" "$W/kotsujin.bin" >/dev/null 2>&1; cat "$P/test/res/joue.txt"
cd "$P/test/res"; python -c "
from PIL import Image
a=[Image.open(f'j{i}.png').convert('RGB') for i in(1,2,3,4)]; w,h=a[0].size; p=Image.new('RGB',(2*w,2*h)); [p.paste(x,((i%2)*w,(i//2)*h)) for i,x in enumerate(a)]; p.save('planche_j.png')"
