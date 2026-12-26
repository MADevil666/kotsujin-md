#!/bin/bash
# bash tout.sh [N] : compile la logique et compare toutes les references en parallele (5 a la fois)
cd "$(dirname "$0")"; bash compile68.sh && [ -f ../megadrive/out/test/jeu.elf ] || { echo "compilation en echec"; exit 1; }; T=$(mktemp -d); ls ref/demo*.pkl ref/niv*.pkl | sed 's#.*/##;s#\.pkl##' | xargs -P10 -I{} sh -c "timeout 170 python compare.py {} $1 > $T/{}.txt 2>&1"; for f in $T/*.txt; do cut -c1-420 $f | head -${L:-9}; done; rm -r $T
