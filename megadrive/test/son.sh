#!/bin/bash
# bash test/son.sh code:images ... : enregistre dans test/res/son/CODE.wav ; code = 256+morceau, 512+bruitage, 768+morceau (fondu apres 5 s). Quatre emulateurs a la fois (MAX=n)
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); O="$P/test/res/son"; mkdir -p "$O"
export ETAT=$((0x$(grep -E " etat" "$P/out/symbol.txt" | head -1 | cut -c1-8) & 0xFFFF)); cp "$P/kotsujin.bin" "$O/essai.bin"; cd "$P/../outils/bizhawk" || exit 1
for m in "$@"; do n=${m%:*}; while [ $(jobs -rp | wc -l) -ge ${MAX:-4} ]; do wait -n; done; until [ $(tasklist //FI 'IMAGENAME eq EmuHawk.exe' 2>/dev/null | grep -c EmuHawk) -lt 8 ]; do sleep 1; done
  rm -f "$O/$n.wav"; sed "s#\./SaveRAM#$W/test/res/son/sav_$n#" "$P/test/cfg.ini" > "$O/cfg_$n.ini"
  CODE=$n timeout 300 ./EmuHawk.exe --config=$W/test/res/son/cfg_$n.ini --dump-type=wave --dump-name=$W/test/res/son/$n.wav --dump-close --dump-length=${m#*:} --lua=$W/test/son.lua $W/test/res/son/essai.bin >/dev/null 2>&1 &
done; wait; ls -l "$O"/*.wav | awk '{print $5,$9}'
