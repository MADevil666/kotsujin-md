#!/bin/bash
# bash test/ouverture.sh : l'ouverture entiere (cas 1) et passee avec START (cas 2) ; test/res/ouv1.txt, ouv2.txt, planches
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); export ETAT=$((0x$(grep -E " etat( |\$)" "$P/out/symbol.txt" | head -1 | cut -c1-8) & 0xFFFF)) TESTDIR="$W/test/res/"; rm -f "$P"/test/res/{o,p}[0-9]*.png
cd "$P/../outils/bizhawk"; for c in 1 2; do sed "s#\./SaveRAM#$W/test/res/savo$c#" "$P/test/cfg.ini" > "$P/test/res/cfgo$c.ini"; CAS=$c timeout 100 ./EmuHawk.exe --config="$W/test/res/cfgo$c.ini" --lua="$W/test/ouverture.lua" "$W/kotsujin.bin" >/dev/null 2>&1 & done; wait
cd "$P/test/res"; cat ouv1.txt | head -90; echo; cat ouv2.txt; python - <<'F'
from PIL import Image; import glob
for q,n in (('o',5),('p',8)):
    L=[Image.open(f).convert('RGB') for f in sorted(glob.glob(q+'[0-9]*.png'))]+[Image.open('ouvz%d.png'%k).convert('RGB') for k in (1,2)]
    p=Image.new('RGB',(n*320,-(-len(L)//n)*224)); [p.paste(x.resize((320,224)),(i%n*320,i//n*224)) for i,x in enumerate(L)]; p.save('planche_%s.png'%q); print(q,len(L),p.size)
F
