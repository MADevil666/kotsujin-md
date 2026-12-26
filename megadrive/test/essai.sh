#!/bin/bash
# bash test/essai.sh : rejoue la demo dans le BizHawk du projet ; captures et mesures dans test/res
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); mkdir -p "$P/test/res"; s() { echo $((0x$(grep -iE " $1( |\$|	)" "$P/out/symbol.txt" | head -1 | cut -c1-8) & 0xFFFF)); }
export ETAT=$(s etat) TESTDIR="$W/test/res/"; rm -f "$P"/test/res/{e*.png,essai.txt,releve.txt}
sed "s#\./SaveRAM#$W/test/res/sav#" "$P/test/cfg.ini" > "$P/test/res/cfg.ini"; cd "$P/../outils/bizhawk"
timeout 80 ./EmuHawk.exe --config="$W/test/res/cfg.ini" --lua="$W/test/essai.lua" "$W/kotsujin.bin" >/dev/null 2>&1; cat "$P/test/res/essai.txt"
cd "$P"; python - <<'F'
import numpy as np
r=np.loadtxt('test/res/releve.txt',int).reshape(-1,7); _,l,a,n,t=r.T[:5]; c=(l+a)/262; f=lambda x,q:round(float(np.percentile(x,q))/2.62)
print('en % de trame : logique mediane',f(l,50),'95e',f(l,95),'max',f(l,100),'; affichage',f(a,50),f(a,95),f(a,100)); print('trames par image :',dict(zip(*[x.tolist() for x in np.unique(t,return_counts=True)])))
w=np.argsort(-c)[:6]; print('pires images',[(int(i),round(float(c[i]),2),int(n[i])) for i in w])
F
