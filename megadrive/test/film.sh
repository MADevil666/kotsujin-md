#!/bin/bash
# bash test/film.sh ["2 5 6"] : planches test/res/film_N.png des transitions vers ces niveaux
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); s() { echo $((0x$(grep -E " $1( |\$)" "$P/out/symbol.txt" | head -1 | cut -c1-8) & 0xFFFF)); }
export ETAT=$(s etat) INV=$(s f1707) TESTDIR="$W/test/res/"; L=${1:-2 3 5 6}; rm -f "$P"/test/res/film*; cd "$P/../outils/bizhawk"
for n in $L; do sed "s#\./SaveRAM#$W/test/res/sav$n#" "$P/test/cfg.ini" > "$P/test/res/cfg$n.ini"; APRES=$n timeout 110 ./EmuHawk.exe --config="$W/test/res/cfg$n.ini" --lua="$W/test/film.lua" "$W/kotsujin.bin" >/dev/null 2>&1 & done; wait
cd "$P/test/res"; python - $L <<'F'
import sys,os; from PIL import Image
for n in sys.argv[1:]:
    p=Image.new('RGB',(8*200,6*140),(255,0,255))
    for k in range(48):
        f='film%s_%02d.png'%(n,k)
        if os.path.exists(f): p.paste(Image.open(f).convert('RGB').resize((198,138)),(k%8*200,k//8*140))
    p.save('film_%s.png'%n)
F
