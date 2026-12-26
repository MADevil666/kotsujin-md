#!/bin/bash
# bash test/suite.sh : enchaine les niveaux 1 a 6 dans la ROM (fin de chaque niveau provoquee, joueur invincible) ; apres essai.sh
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); s() { echo $((0x$(grep -E " $1( |\$)" "$P/out/symbol.txt" | head -1 | cut -c1-8) & 0xFFFF)); }
export ETAT=$(s etat) INV=$(s f1707) TESTDIR="$W/test/res/"; rm -f "$P"/test/res/s[0-9]_*.png
cd "$P/../outils/bizhawk"; timeout 110 ./EmuHawk.exe --config="$W/test/res/cfg.ini" --lua="$W/test/suite.lua" "$W/kotsujin.bin" >/dev/null 2>&1; cat "$P/test/res/suite.txt"
