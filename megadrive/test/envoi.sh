#!/bin/bash
# [ROM=..] [NIV=n] bash test/envoi.sh NOM DEBUT FIN : niveau n, ou demo de l'area X
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); s() { echo $((0x$(grep -aE " $1([.]lto[^ ]*)?( |\$)" "$P/out/symbol.txt" | head -1 | cut -c1-8) & 0xFFFF)); }
export TESTDIR="$W/test/res/" ETAT=$(s etat) DEMON=$(s demo_n) NOM=$1 DEBUT=$2 FIN=$3; sed "s#\./SaveRAM#$W/test/res/save$1#" "$P/test/cfg.ini" > "$P/test/res/cfge$1.ini"; cd "$P/../outils/bizhawk"
timeout 112 ./EmuHawk.exe --config="$W/test/res/cfge$1.ini" --lua="$W/test/envoi.lua" "${ROM:-$W/kotsujin.bin}" >/dev/null 2>&1; cat "$P/test/res/envoi_$1.txt"
