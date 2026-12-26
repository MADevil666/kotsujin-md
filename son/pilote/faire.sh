#!/bin/bash
# bash son/pilote/faire.sh : assemble le pilote XGM2 modifie -> src/drv_xgm2.s (il remplace celui de SGDK a l'edition de liens)
cd "$(dirname "$0")"; G=$(cygpath -m "$PWD/../../outils/sgdk")
"$G/bin/sjasm.exe" -i. -i"$G/inc" -i"$G/inc/snd" drv_xgm2.s80 drv_xgm2.o80 out.lst && "$G/bin/bintos.exe" drv_xgm2.o80 && mv drv_xgm2.s ../../megadrive/src/ ; grep -n "FMCom_wait1\b" out.lst | head -1; rm -f drv_xgm2.o80 drv_xgm2.h out.lst
