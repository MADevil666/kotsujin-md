#!/bin/bash
# bash test/memoire.sh : a lancer apres chaque mk.sh ; une reservation de memoire vive qui echoue ne se voit pas autrement
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); s() { echo $((0x$(grep -aE " $1([.]lto[^ ]*)?( |\$)" "$P/out/symbol.txt" | head -1 | cut -c1-8) & 0xFFFF)); }
export TESTDIR="$W/test/res/" ETAT=$(s etat) IM=$(s im) CASES=$(s cases) TEXTE=$(s texte) CORPST=$(s corps_t) BALT0=$(s bal_t); export BALT1=$((BALT0+4)); rm -f "$P/test/res/memoire.txt"
sed "s#\./SaveRAM#$W/test/res/savmem#" "$P/test/cfg.ini" > "$P/test/res/cfgmem.ini"; cd "$P/../outils/bizhawk"; timeout 60 ./EmuHawk.exe --config="$W/test/res/cfgmem.ini" --lua="$W/test/memoire.lua" "${ROM:-$W/kotsujin.bin}" >/dev/null 2>&1; cat "$P/test/res/memoire.txt"; grep -q ": bon" "$P/test/res/memoire.txt"
