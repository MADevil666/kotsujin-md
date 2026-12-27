#!/bin/bash
# programme du deuxieme processeur -> out/sub/sub.bin (a partir de 10000), debut.bin (vecteurs), src/sub_adr.h (adresses lues par cd.h)
cd "$(dirname "$0")/.."; S=../outils/sgdk/bin; O=out/sub; mkdir -p $O; rm -f $O/*
A="-B$S/ -m68000 -c -DSUB -x assembler-with-cpp -Wa,--register-prefix-optional,--bitwise-or"; C="-B$S/ -m68000 -c -DSUB ${OPT:--O2} -fomit-frame-pointer -ffreestanding -fno-builtin -fms-extensions -fno-web -fno-gcse -ffunction-sections -fdata-sections -fno-common -Wall -Wno-unused -Wno-misleading-indentation"
for f in affiche_a logique_a vues_a; do $S/gcc.exe $A src/$f.s -o $O/$f.o & done; $S/as.exe -m68000 sub/debut.s -o $O/debut.o & $S/as.exe -m68000 -Isrc sub/binaires.s -o $O/binaires.o &
for f in jeu jeu_donnees affiche sprites_d donnees boulettes explos corps volets; do $S/gcc.exe $C src/$f.c -o $O/$f.o & done; $S/gcc.exe $C sub/sub.c -o $O/sub.o & wait
$S/ld.exe -T sub/sub.ld --gc-sections -e debut -u principal $O/debut.o $O/*[!t].o ../outils/sgdk/lib/libgcc.a -o $O/sub.elf -Map $O/sub.map || exit 1
$S/nm.exe $O/sub.elf > $O/sub.sym; $S/objcopy.exe -O binary -j .text $O/sub.elf $O/sub.bin; $S/objcopy.exe -O binary -j .debut $O/sub.elf $O/debut.bin
python - <<'P' || exit 1
S={l.split()[2]:int(l.split()[0],16) for l in open('out/sub/sub.sym') if len(l.split())==3}
CH=[l.split('(')[1].split('_c =')[0] for l in open('sub/sub.ld') if l.startswith('PROVIDE')]
e=[n for n in CH+['ray_on'] if n in CH and S.get(n,0x8000)>=0x8000]
if e: raise SystemExit('ADRESSAGE COURT IMPOSSIBLE (deuxieme processeur) : %s'%e)
print('deuxieme processeur : variables jusqu a %x, programme jusqu a %x, tout jusqu a %x (pile en 80000)'%(S['_finbss'],S['_fin'],S['_tout']))
if S['_tout']>0x7F000: raise SystemExit('MEMOIRE DU MEGA-CD : trop de %d octets'%(S['_tout']-0x7F000))
open('src/sub_adr.h','w').write('/* genere par sub/mk.sh */\n'+''.join('#define SUB_%s 0x%XUL\n'%(a,S[b]) for a,b in(('FIN','_fin'),('D','ZONE_D'),('A','ZONE_A'),('CARTE','ZONE_CARTE'))))
P
