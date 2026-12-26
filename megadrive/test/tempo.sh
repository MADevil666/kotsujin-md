#!/bin/bash
# bash test/tempo.sh : son de quatre niveaux joues dans la ROM (joueur invincible), musique calee sur le PC-98 au debut et a la fin
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); O="$P/test/res/son"; mkdir -p "$O"; export LIMITE=3500 TESTDIR="$W/test/res/son/" GRAINE=2225564115
export ETAT=$((0x$(grep -E " etat" "$P/out/symbol.txt" | head -1 | cut -c1-8) & 0xFFFF)); cd "$P/../outils/bizhawk"
for n in 1 3 4 5; do sed "s#\./SaveRAM#$W/test/res/son/savt$n#" "$P/test/cfg.ini" > "$O/cfgt$n.ini"
 NIV=$n timeout 110 ./EmuHawk.exe --config="$W/test/res/son/cfgt$n.ini" --dump-type=wave --dump-name="$W/test/res/son/niv$n.wav" --dump-close --dump-length=4000 --lua="$W/test/niveau.lua" "$W/kotsujin.bin" >/dev/null 2>&1 & done; wait
cd "$P/../son"; python - <<'F'
from compare import *
for k in (1,3,4,5):
    x=load(GEN+'/../megadrive/test/res/son/niv%d.wav'%k); X=bd(x); T=bd(ref(k,50,'fm')); m=1500; d=cale(X[:,:3500],T[:,:m]); L=[]
    for s in (1000,2000,3000,4000): q=min(s,T.shape[1]-m-5); lo=max(0,d+q-200); L.append('%+.2f'%((cale(X[:,lo:lo+m+500],T[:,q:q+m])+lo-d-q)/100))
    print('niveau',k,': %.0f s, musique a %.2f s, ecart a 10, 20, 30, 35 s :'%(len(x)/44100,d/100),' '.join(L),'| crete %.0f %%'%(abs(x).max()/327.67))
F
