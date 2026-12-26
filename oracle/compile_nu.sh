#!/bin/bash
# compile la logique seule pour le 68000 -> megadrive/out/test/jeu.elf (essais dans Unicorn)
cd "$(dirname "$0")/../megadrive"; S=../outils/sgdk/bin; mkdir -p out/test; rm -f out/test/jeu.elf
$S/as.exe -m68000 -Isrc src/binaires.s -o out/test/spr.o; $S/gcc.exe -B$S/ -m68000 -c  -x assembler-with-cpp -Wa,--register-prefix-optional,--bitwise-or src/affiche_a.s -o out/test/aff.o; $S/gcc.exe -B$S/ -m68000 -c -x assembler-with-cpp -Wa,--register-prefix-optional,--bitwise-or src/logique_a.s -o out/test/log.o
$S/as.exe -m68000 --register-prefix-optional --bitwise-or src/vues_a.s -o out/test/vues.o
$S/gcc.exe -B$S/ -m68000 -O2 -fomit-frame-pointer -Wall -Wno-unused -Wno-misleading-indentation -ffreestanding -nostdlib -fno-common -fdata-sections -Wl,-T,../oracle/essai68.ld -Wl,--no-warn-rwx-segments  $OPT src/jeu.c src/jeu_donnees.c src/affiche.c src/sprites_d.c src/donnees.c src/boulettes.c src/explos.c src/corps.c src/volets.c out/test/spr.o out/test/aff.o out/test/log.o out/test/vues.o -o out/test/jeu.elf ../outils/sgdk/lib/libgcc.a 2>&1 | grep -E "error|warning|undefined" | head -40
$S/nm.exe out/test/jeu.elf > out/test/jeu.sym; $S/size.exe out/test/jeu.elf | tail -1
python ram_courte.py out/test/jeu.sym
