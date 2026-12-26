#!/bin/bash
# [ROM=.. SYM=.. NOM=.. IMAGES="a b"] bash test/demo.sh NUMERO... : demos entieres jusqu'au classement (0 a 3)
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); Y=${SYM:-$P/out/symbol.txt}; s() { echo $((0x$(grep -aE " $1([.]lto[^ ]*)?( |\$)" "$Y" | head -1 | cut -c1-8) & 0xFFFF)); }
mkdir -p "$P/test/res/demo"; export ETAT=$(s etat) DEMON=$(s demo_n) TESTDIR="$W/test/res/demo/"; Q=${NOM:-d}; cd "$P/../outils/bizhawk"
for k in $*; do sed "s#\./SaveRAM#$W/test/res/demo/sav$Q$k#" "$P/test/cfg.ini" > "$P/test/res/demo/$Q$k.ini"; NUMERO=$k NOM=$Q$k timeout ${DUREE:-110} ./EmuHawk.exe --config="$W/test/res/demo/$Q$k.ini" --lua="$W/test/demo.lua" "${ROM:-$W/kotsujin.bin}" >/dev/null 2>&1 & done; wait
for k in $*; do cat "$P/test/res/demo/$Q$k.txt"; done
