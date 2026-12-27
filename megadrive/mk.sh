#!/bin/bash
# bash mk.sh [data [niveau]] : compile -> kotsujin.bin avec le SGDK du projet (outils/sgdk) ; data : regenere les donnees
cd "$(dirname "$0")"; export GDK=$(cygpath -m "$PWD/../outils/sgdk"); mkdir -p out
if [ "$1" = data ]; then python gen/decor.py ${2:-1} || exit 1; fi
bash sub/mk.sh || exit 1; touch src/binaires.s
[ -n "$(find src -name '*.bin' -newer src/binaires.s)" ] && touch src/binaires.s   # make ne suit pas les .bin inclus
"$GDK/bin/make.exe" -f "$GDK/makefile.gen" -j8 release > out/make.txt 2>&1; e=$?
sed 's/\x1b\[[0-9;]*[mK]//g' out/make.txt | grep -E "error|undefined|warning|relocation|Error [0-9]" | grep -v "misleading\|fallthrough\|unused-" | cut -c1-230 | head -40
[ $e = 0 ] && python ram_courte.py out/symbol.txt || { echo "ECHEC : kotsujin.bin pas refait"; exit 1; }
b=$((0x$(grep " _bend" out/symbol.txt | cut -c1-8) & 0xFFFF)); [ $b -le $((0xCE00)) ] || { echo "MEMOIRE VIVE : _bend $b, trop haut de $((b-0xCE00)) octets : corps_t (boss 3) ne serait plus alloue"; exit 1; }   # CDF4 passe, CE34 non
[ $e = 0 ] && cp out/rom.bin kotsujin.bin && ls -l kotsujin.bin
