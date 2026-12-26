#!/bin/bash
# bash test/corps_pause.sh : pause et CONTINUE ? devant le corps du boss 3 au plan A (test/corps_pause.lua ; 1 : sans classement, 2 : avec saisie du nom)
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); s() { local v=$(grep -aE " $1([.][^ 	]*)?([ 	]|\$)" "$P/out/symbol.txt" | head -1 | cut -c1-8); [ -n "$v" ] && echo $((0x$v & 0xFFFF)) || echo "corps_pause.sh : $1 absent" >&2; }
export TESTDIR="$W/test/res/" ETAT=$(s etat) CVU=$(s corps_vu) CPL=$(s corps_place) CT=$(s corps_t) DEMO=$(s demo) F1707=$(s f1707) F1708=$(s f1708) SCO=$(($(s jou)+8)); cd "$P/../outils/bizhawk"
for q in 1 2; do rm -f "$P/test/res/cpause$q.txt"; sed "s#\./SaveRAM#$W/test/res/savp$q#" "$P/test/cfg.ini" > "$P/test/res/cfgp$q.ini"; Q=$q timeout 105 ./EmuHawk.exe --config="$W/test/res/cfgp$q.ini" --lua="$W/test/corps_pause.lua" "$W/kotsujin.bin" >/dev/null 2>&1 & done; wait; for q in 1 2; do echo "== $q"; cat "$P/test/res/cpause$q.txt"; done
