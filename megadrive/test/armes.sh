#!/bin/bash
# bash test/armes.sh : armes a pleine puissance dans la ROM ; planche_a.png (une ligne par arme : bleu+missiles, rouge+missiles, jaune+freeway)
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); s() { echo $((0x$(grep -E " $1( |\$)" "$P/out/symbol.txt" | head -1 | cut -c1-8) & 0xFFFF)); }
export ETAT=$(s etat) JOU=$(s jou) TESTDIR="$W/test/res/"; rm -f "$P"/test/res/a[1-3]?.png; cd "$P/../outils/bizhawk"; i=0
for c in "3 1 1" "1 0 1" "3 2 2"; do set -- $c; i=$((i+1)); sed "s#\./SaveRAM#$W/test/res/sava$i#" "$P/test/cfg.ini" > "$P/test/res/cfga$i.ini"; Q=$i N=$1 TA=$2 TS=$3 timeout 80 ./EmuHawk.exe --config="$W/test/res/cfga$i.ini" --lua="$W/test/armes.lua" "$W/kotsujin.bin" >/dev/null 2>&1 & done; wait
cd "$P/test/res"; python -c "
from PIL import Image
p=Image.new('RGB',(224*6,224*3))
for i in range(3):
    for k in range(6): p.paste(Image.open(f'a{i+1}{k+1}.png').convert('RGB').crop((0,0,224,224)),(224*k,224*i))
p.save('planche_a.png')"
