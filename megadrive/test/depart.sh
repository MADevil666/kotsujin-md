#!/bin/bash
# bash test/depart.sh : tuiles des sprites en memoire video comparees a la ROM au debut d'une demo et d'une partie, ouverture vue en entier ou passee (a lancer apres mk.sh)
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); R="$P/test/res/depart"; mkdir -p "$R"; rm -f "$R"/*.vram "$R"/*.ram "$R"/*.png; export TESTDIR="$W/test/res/depart/" ETAT=$((0x$(grep -E " etat( |$)" "$P/out/symbol.txt" | head -1 | cut -c1-8) & 0xFFFF))
cd "$P/../outils/bizhawk"; for c in pdemo pcode ppartie ndemo ncode npartie; do sed "s#\./SaveRAM#$W/test/res/depart/sav$c#" $P/test/cfg.ini > "$R/$c.ini"; CAS=$c timeout 110 ./EmuHawk.exe --config="$W/test/res/depart/$c.ini" --lua="$W/test/depart.lua" "$W/kotsujin.bin" >/dev/null 2>&1 & done; wait
cd "$P"; python test/depart.py
