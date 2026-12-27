#!/bin/bash
# bash test/cd_niveaux.sh [IMAGES [cd|sans]] : comme niveaux.sh, dans Genesis Plus GX avec un Mega-CD
cd "$(dirname "$0")/.."; mkdir -p test/res; rm -f test/res/$([ "${2:-cd}" = cd ] || echo sans_)niv[1-7].txt
for n in ${NIVS:-1 2 3 4 5 6 7}; do g=$(cd ../oracle; python -c "
from reference import Ref,PLAGES; import os
o=0
if not os.path.exists('ref/niv$n.pkl'): print(2225564115); raise SystemExit
b=Ref('niv$n')[0]
for q,a,k in PLAGES:
    if q=='c' and a<=0xC51A<a+k: print(int.from_bytes(b[o+0xC51A-a:o+0xC51E-a],'little'))
    o+=k"); timeout 170 python test/cd_niveau.py $n ${1:-3500} $g ${2:-cd} & done; wait; x=; [ "${2:-cd}" = cd ] || x=sans_; python test/cd_bilan.py $x
