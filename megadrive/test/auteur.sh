#!/bin/bash
# bash test/auteur.sh : nom de l'auteur du portage au debut de l'ouverture (cas 1), et ouverture passee pendant qu'il est affiche (cas 2) -> test/res/auteur/planche.png
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); mkdir -p "$P/test/res/auteur"; export ETAT=$((0x$(grep -E " etat( |\$)" "$P/out/symbol.txt" | head -1 | cut -c1-8) & 0xFFFF)) TESTDIR="$W/test/res/auteur/"
cd "$P/../outils/bizhawk"; for c in 1 2; do sed "s#\./SaveRAM#$W/test/res/auteur/sav$c#" "$P/test/cfg.ini" > "$P/test/res/auteur/cfg$c.ini"; CAS=$c PASSE=$(((c-1)*120)) IMAGES="20 40 70 200 212 220 228 234 238 240 300 430 480" timeout 60 ./EmuHawk.exe --config="$W/test/res/auteur/cfg$c.ini" --lua="$W/test/auteur.lua" "$W/kotsujin.bin" >/dev/null 2>&1 & done; wait
cd "$P/test/res/auteur"; python - <<'F'
from PIL import Image; import glob
L=sorted(glob.glob('a[12]_*.png')); p=Image.new('RGB',(4*322,-(-len(L)//4)*226),(90,0,90)); [p.paste(Image.open(f).convert('RGB').resize((320,224)),(i%4*322,i//4*226)) for i,f in enumerate(L)]; p.save('planche.png'); print([f[1:-4] for f in L])
Image.open('a1_0200.png').convert('RGB').resize((320,224)).crop((40,170,280,224)).resize((960,216),0).save('zoom.png')
F
