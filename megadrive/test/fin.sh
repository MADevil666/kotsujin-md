#!/bin/bash
# [FILM=a-b,c-d] [T=secondes] bash test/fin.sh RANG... : fin du jeu en NORMAL MODE ; captures test/res/fin/rRANG_TRAME.png
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); s() { echo $((0x$(grep -E " $1(\.lto_priv\.0)?( |\$)" "$P/out/symbol.txt" | head -1 | cut -c1-8) & 0xFFFF)); }
export ETAT=$(s etat) JOU=$(s jou) F1707=$(s f1707) NIVEAU=$(s niveau) RANG=$(s rang) MANIA=$(s mania) TESTDIR="$W/test/res/fin/"; mkdir -p "$P/test/res/fin"; cd "$P/../outils/bizhawk"
for q in $@; do rm -f "$P"/test/res/fin/r${q}_*.png; rm -rf "$P/test/res/fin/sav$q"; sed "s#\./SaveRAM#$W/test/res/fin/sav$q#" "$P/test/cfg.ini" > "$P/test/res/fin/c$q.ini"; NOM=r$q RG=$q timeout ${T:-110} ./EmuHawk.exe --config="$W/test/res/fin/c$q.ini" --lua="$W/test/fin.lua" "$W/kotsujin.bin" >/dev/null 2>&1 & done; wait; for q in $@; do echo "== rang $q"; cat "$P/test/res/fin/r$q.txt"; done
