#!/bin/bash
# bash test/corps.sh "DEBUT:FIN ..." : corps du boss 3 au plan A dans la ROM (test/corps.lua)
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); s() { echo $((0x$(grep -aE " $1([.][^ 	]*)?([ 	]|\$)" "$P/out/symbol.txt" | head -1 | cut -c1-8) & 0xFFFF)); }
export TESTDIR="$W/test/res/" ETAT=$(s etat) CVU=$(s corps_vu) CPL=$(s corps_place) CT=$(s corps_t); echo "corps_vu $CVU corps_place $CPL corps_t $CT"; cd "$P/../outils/bizhawk"
for k in $1; do d=${k%:*}; rm -f "$P/test/res/corps$d.txt"; sed "s#\./SaveRAM#$W/test/res/savc$d#" "$P/test/cfg.ini" > "$P/test/res/cfgc$d.ini"; DEBUT=$d LIMITE=${k#*:} timeout ${DUREE:-110} ./EmuHawk.exe --config="$W/test/res/cfgc$d.ini" --lua="$W/test/corps.lua" "$W/kotsujin.bin" >/dev/null 2>&1 & done; wait
for k in $1; do cat "$P/test/res/corps${k%:*}.txt"; done
