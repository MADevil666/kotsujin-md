#!/bin/bash
# bash test/manette.sh chemin/mame.exe : manette branchee, port muet ou port a 0 pendant 600 images ; START doit ensuite mener au titre puis a la partie (photos dans test/res/manette)
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); cd "$(dirname "$1")"
for m in pad rien bas; do d="$W/test/res/manette/$m"; mkdir -p "$d"; rm -rf "$d/genesis" "$d/r"; cp "$W/kotsujin.bin" "$d/r.bin"
  T_MODE=$m timeout 100 "./$(basename "$1")" genesis -cart "$d/r.bin" -video none -sound none -nothrottle -skip_gameinfo -snapview native -snapshot_directory "$d" -nvram_directory "$d" -cfg_directory "$d" -autoboot_script "$W/test/manette_mame.lua" > "$d/log.txt" 2>&1 & done; wait
ls "$W"/test/res/manette/*/*/*.png
