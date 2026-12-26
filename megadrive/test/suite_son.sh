#!/bin/bash
# bash test/suite_son.sh : son de la partie enchainee (suite.lua) -> test/res/son/suite.wav ; niveau sonore par seconde
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); s() { echo $((0x$(grep -E " $1( |\$)" "$P/out/symbol.txt" | head -1 | cut -c1-8) & 0xFFFF)); }
mkdir -p "$P/test/res/son"; export ETAT=$(s etat) INV=$(s f1707) TESTDIR="$W/test/res/son/"; cd "$P/../outils/bizhawk"; sed "s#\./SaveRAM#$W/test/res/son/savs#" "$P/test/cfg.ini" > "$P/test/res/son/cfgs.ini"
timeout 110 ./EmuHawk.exe --config="$W/test/res/son/cfgs.ini" --dump-type=wave --dump-name="$W/test/res/son/suite.wav" --dump-close --dump-length=10300 --lua="$W/test/suite.lua" "$W/kotsujin.bin" >/dev/null 2>&1; cat "$P/test/res/son/suite.txt" | grep niveau
cd "$P/../son"; python - <<'F'
from rend98 import *
x=load(GEN+'/../megadrive/test/res/son/suite.wav'); from scipy.signal import butter,sosfilt; h=sosfilt(butter(6,5000,'high',fs=44100,output='sos'),x)
print('seconde : niveau total/aigu (dB), crete %.0f %%'%(abs(x).max()/327.67)); e=lambda y,i:round(20*np.log10(y[i*44100:(i+1)*44100].std()+1)); print(' '.join('%d:%d/%d'%(i,e(x,i),e(h,i)) for i in range(0,len(x)//44100)))
F
