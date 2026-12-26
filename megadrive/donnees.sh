#!/bin/bash
# bash megadrive/donnees.sh : regenere tous les fichiers tires du jeu d'origine (sourcepc98), dans l'ordre ; ensuite bash megadrive/mk.sh
# Avant : outils/sgdk (SGDK 2.11 + outils/sgdk_modifs/sgdk.patch), extraction/police.bin et police2.bin (emulation/police.py, police2.py), outils/np2kai/FONT.ROM, son/journaux/*.npz (son/relever.py 0 a 14)
cd "$(dirname "$0")/.."; set -e; export PYTHONUTF8=1
f() { echo "== $*"; "$@"; }
f python extraction/archive.py
mkdir -p oracle/ref oracle/etats oracle/couv megadrive/out/test; (cd oracle; f python images_jeu.py) > /dev/null
cp extraction/data/game/TRACEDAT.001 megadrive/src/trace1.bin; cp extraction/data/game/TRACEDAT.002 megadrive/src/trace2.bin; cp extraction/data/game/TRACEDAT.004 megadrive/src/trace4.bin; cp extraction/data/game/TRACEDAT.007 megadrive/src/trace7.bin
[ -f son/bruits.json ] || (cd son; f python relever_bruits.py)
f python son/bruits.py & b=$!; f python son/musique.py & m=$!
f python megadrive/gen/sprites.py; f python megadrive/gen/jeu_donnees.py; f python megadrive/gen/boulettes.py; f python megadrive/gen/explosions.py; f python megadrive/gen/decor.py; f python megadrive/gen/places.py; (cd megadrive; f python gen/vol_tables.py)
wait $b; wait $m
cd megadrive/src; [ -s film.bin ] || { printf '\0\0' > film.bin; printf '\0\0' > film_t.bin; }   # l'ouverture precalculee se fait avec le jeu lui-meme
cd ../../oracle; f bash compile68.sh; [ -f etats/niv0.pkl ] || f python prepare0.py; [ -f ref/niv0.pkl ] || f python reference.py niv0 1256; f python film.py
