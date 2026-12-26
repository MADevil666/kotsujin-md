#!/bin/bash
# bash test/decor.sh [IMAGES] ["NIVEAUX"] : decor affiche par la ROM contre decor d'origine, trame par trame (7 BizHawk a la fois). DEBUT=n : ne controle qu'a partir de l'image n (fin des niveaux, decor en boucle)
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); s() { local v=$(grep -aE " $1([.]lto[^ ]*)?( |\$)" "$P/out/symbol.txt" | head -1 | cut -c1-8); [ -n "$v" ] && echo $((0x$v & 0xFFFF)) || echo "decor.sh : $1 absent de symbol.txt" >&2; }
export LIMITE=${1:-2500} TESTDIR="$W/test/res/" SRC="$W/src/" ETAT=$(s etat) DEFIL=$(s defilpx) NIVA=$(s niveau) LIG=$(s lig) LIGN=$(s lig_n) LIGR=$(s lig_r) DEBUT=${DEBUT:-1}; for v in $ETAT/$DEFIL/$NIVA/$LIG/$LIGN/$LIGR; do case "/$v/" in *//*) exit 1;; esac; done; L=${2:-1 2 3 4 5 6 7}; [ -n "$GARDE" ] || rm -f "$P"/test/res/decor*; cd "$P/../outils/bizhawk"
for n in $L; do sed "s#\./SaveRAM#$W/test/res/sav$n#" "$P/test/cfg.ini" > "$P/test/res/cfg$n.ini"
  read OT OC < <(python - "$P/src/donnees.c" $n <<'F'
import re,sys
s=open(sys.argv[1],encoding='utf8').read(); s=s[s.index('NIVEAUX[8]'):]; m=re.findall(r'DECORS\+(\d+)[^{]*?CARTES\)?\+(\d+)',s)[int(sys.argv[2])]; print(m[0],int(m[1])*(1 if '(const U16*)(CARTES' in s else 2))
F
)
  OT=$OT OC=$OC NIV=$n timeout ${DUREE:-112} ./EmuHawk.exe --config="$W/test/res/cfg$n.ini" --lua="$W/test/decor.lua" "$W/kotsujin.bin" >/dev/null 2>&1 &
done; wait; cd "$P"; for n in $L; do cat test/res/decor$n.txt; done
