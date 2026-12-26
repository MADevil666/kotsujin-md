#!/bin/bash
# bash test/boss.sh IMAGES "NIVEAUX" : boulettes en cases du plan A pendant les boss, dans la ROM ; DEBUT, DUREE comme decor.sh ; AVANT=1 : des l image DEBUT, sans attendre le boss
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); s() { local v=$(grep -aE " $1([.]lto[^ ]*)?( |\$)" "$P/out/symbol.txt" | head -1 | cut -c1-8); [ -n "$v" ] && echo $((0x$v & 0xFFFF)) || { echo "boss.sh : $1 absent" >&2; echo -1; }; }
n() { grep -ohE "define $1 +\(?[0-9]+" "$P"/src/*.h | grep -oE "[0-9]+$" | head -1; }
export LIMITE=$1 TESTDIR="$W/test/res/" SRC="$W/src/" ETAT=$(s etat) BALPRET=$(s bal_pret) ETOC=$(s etoc) ETON=$(s eto_n) ETOPAGE=$(s eto_page) BALNC=$(s bal_nc) BALT=$(s bal_t) GEL=$(s f1709) CVU=$(s corps_vu) CPL=$(s corps_place) CT=$(s corps_t) F1707=$(s f1707) TEXTEN=$(s texte_n) DEBUT=${DEBUT:-1} BALN=$(n BAL_N) MAXETO=$((144+$(n MAXCASB))) TDECOR=$((2+$(n PANNEAU_N)))
for v in $ETAT $BALPRET $ETOC $ETON $ETOPAGE $BALNC $GEL; do [ "$v" = -1 ] && exit 1; done; cd "$P/../outils/bizhawk"
for k in $2; do rm -f "$P/test/res/boss$k.txt"; sed "s#\./SaveRAM#$W/test/res/sav$k#" "$P/test/cfg.ini" > "$P/test/res/cfg$k.ini"; NIV=$k timeout ${DUREE:-110} ./EmuHawk.exe --config="$W/test/res/cfg$k.ini" --lua="$W/test/boss.lua" "$W/kotsujin.bin" >/dev/null 2>&1 & done; wait
for k in $2; do cat "$P/test/res/boss$k.txt"; done
