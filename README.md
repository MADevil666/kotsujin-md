# Kotsujin — Mega Drive port

*[Version française plus bas](#kotsujin--portage-mega-drive).*

Unofficial Mega Drive / Genesis port of **Flame Zapper Kotsujin** (骨塵), a vertical shoot 'em up made by the doujin group
**CO2-PRO** for the NEC PC-98. It is based on the final version, 2.0. Hobby project, non-commercial.

The whole game is here: five areas and their bosses, the final sequence, the story and the staff roll, area X (SCORE MODE), six ranks,
the opening, the four demos, 15 tunes and 26 sound effects. Scores, settings and progress are saved.

The ROM is available in the repository's [*Releases*](https://github.com/MADevil666/kotsujin-md/releases/latest) and on [itch.io](https://madevil666.itch.io/flame-zapper-kotsujin). It has been tested on real hardware (WonderMega RG-M1 with a Mega EverDrive Pro) and in the BizHawk emulator. It is made for 60 Hz consoles; 50 Hz has only been tried in an emulator.

**Mega-CD / Sega CD support (since v1.1.0)**: with a Mega-CD attached, the same ROM uses its second 68000 to run the game engine, which removes almost all slowdown: on average 99% of the original speed instead of 89% (measured in an emulator over 9,000 frames per level). "MEGA-CD" appears on the title screen when it is in use. Without one, the game runs as before. Hold C at power-on to ignore the Mega-CD.

**Mega EverDrive Pro without a Mega-CD:** the cartridge can provide the Mega-CD itself, through its FPGA core. Thanks to SlangWon for finding this!

1. On the SD card, create a folder named `kotsujin`.
2. Put the ROM in it, renamed to `kotsujin.bin`.
3. In the same folder, create a text file named `kotsujin.cue` containing:
   ```
   FILE "kotsujin.bin" Binary
   TRACK 01 AUDIO
    INDEX 01 00:00:00
   ```
4. In the EverDrive menu, open the folder and launch `kotsujin.bin` directly. Do not start the folder as a Mega-CD game.

"MEGA-CD" on the title screen means it is working.

**[Illustrated guide](https://claude.ai/artifact/3ea4Yzkk6FggCwfZaRQv1h)**: the game, how to play, how the port works, its speed, and what had to be adapted
(also [in French](https://claude.ai/artifact/P9fXva3aJubpzTDrfFXU3S)).

This repository contains **only the port's tools and source code**: no file, graphics or music from the original game.
To build it, you need the original game and to regenerate the data (see below).

## Credits

- Original game, graphics and music: **CO2-PRO**. All rights to the game belong to its authors.
- Mega Drive port: MADevil, with the help of an AI assistant (Claude).
- [SGDK](https://github.com/Stephane-D/SGDK) (Stephane Dallongeville). `megadrive/src/drv_xgm2.s` and `son/pilote/` are a modified version of its XGM2 sound driver, `megadrive/src/dma_petit.c` of its DMA module.
- [NP2kai](https://github.com/AZO234/NP2kai), the PC-98 emulator used to observe the original (our changes are in `outils/np2kai/modifs/`), [Unicorn](https://www.unicorn-engine.org/) and BizHawk.
- SEGA and Mega Drive are trademarks of SEGA.

## How it works

The PC-98 has an x86 processor and the Mega Drive a 68000, so the original program cannot run on the console. The game was rewritten in C and
68000 assembly from a disassembly of the original. Its logic is compared with the PC-98 program frame by frame, both running in processor emulators.
Graphics, levels and music are converted from the original files by Python scripts; the music comes from a log of what the real PC-98 driver writes to the sound chip.

| Folder | Contents |
|---|---|
| `extraction/` | readers for the original archives and images, x86 disassembler |
| `emulation/` | measurements in the PC-98 emulator |
| `megadrive/gen/` | converters: backgrounds, sprites, game tables, one display routine per picture |
| `megadrive/src/` | the game (SGDK): `main.c`, logic `jeu.c` and `logique_a.s`, sprite engine `affiche_a.s`, sound `son.c` |
| `megadrive/sub/` | the program run by the Mega-CD's processor |
| `megadrive/test/` | automated tests in BizHawk, and in Genesis Plus GX for the Mega-CD |
| `oracle/` | the original run in Unicorn, and the comparison with the port |
| `son/` | music and sound effects, modified XGM2 driver |
| `outils/` | our patches for SGDK and NP2kai, PC-98 disk image tools |

Detailed technical notes are in [`megadrive/README.md`](megadrive/README.md) (in French).

## Building

- Windows, Git Bash, Python 3 with `numpy`, `Pillow`, `unicorn` (and `scipy`, `capstone` for some analysis tools).
- The original game in `sourcepc98/`.
- [SGDK 2.11](https://github.com/Stephane-D/SGDK) in `outils/sgdk/`, then, from that folder, `patch -p1 < ../sgdk_modifs/sgdk.patch`.
- The PC-98 font `FONT.ROM` in `outils/np2kai/`, and the game's special characters, `extraction/police.bin` and `police2.bin`, captured in NP2kai by `emulation/police.py` and `police2.py`.

1. Music logs, from `son/`: `python relever.py K` for K from 0 to 14 (after `python extraction/archive.py`).
2. `bash megadrive/donnees.sh` converts everything.
3. `bash megadrive/mk.sh` produces `megadrive/kotsujin.bin`.

---

# Kotsujin — portage Mega Drive

Portage Mega Drive non officiel de **Flame Zapper Kotsujin** (骨塵), un shoot'em up vertical créé par le groupe amateur japonais
**CO2-PRO** sur NEC PC-98. Il part de la version finale, la 2.0. Projet d'amateur, sans but commercial.

Le jeu est complet : cinq areas et leurs boss, la séquence finale, l'histoire et le générique, l'area X (SCORE MODE), six niveaux de difficulté,
l'ouverture, les quatre démos, 15 musiques et 26 bruitages. Scores, réglages et progression sont sauvegardés.

La ROM est dans les [*Releases*](https://github.com/MADevil666/kotsujin-md/releases/latest) du dépôt et sur [itch.io](https://madevil666.itch.io/flame-zapper-kotsujin). Elle a été testée sur une vraie console (WonderMega RG-M1 avec un Mega EverDrive Pro) et dans l'émulateur BizHawk. Elle est prévue pour les consoles 60 Hz ; le 50 Hz n'a été essayé qu'en émulateur.

**Avec un Mega-CD (depuis la v1.1.0)** : si un Mega-CD est branché, la même ROM confie le moteur du jeu à son deuxième 68000, ce qui supprime presque tous les ralentissements : 99 % de la vitesse d'origine en moyenne au lieu de 89 % (mesuré en émulateur sur 9 000 images par niveau). « MEGA-CD » s'affiche à l'écran titre quand il sert. Sans lui, le jeu tourne comme avant. Tenir C à l'allumage pour ne pas s'en servir.

**Mega EverDrive Pro sans Mega-CD :** la cartouche peut fournir elle-même le Mega-CD, grâce à son cœur FPGA. Merci à SlangWon pour la trouvaille !

1. Sur la carte SD, créer un dossier nommé `kotsujin`.
2. Y mettre la ROM, renommée en `kotsujin.bin`.
3. Dans le même dossier, créer un fichier texte nommé `kotsujin.cue` contenant :
   ```
   FILE "kotsujin.bin" Binary
   TRACK 01 AUDIO
    INDEX 01 00:00:00
   ```
4. Dans le menu de l'EverDrive, ouvrir le dossier et lancer directement `kotsujin.bin`. Ne pas lancer le dossier comme un jeu Mega-CD.

Si « MEGA-CD » s'affiche à l'écran titre, ça marche.

**[Guide illustré](https://claude.ai/artifact/P9fXva3aJubpzTDrfFXU3S)** : le jeu, comment jouer, le fonctionnement du portage, sa vitesse et ce qu'il a fallu adapter
(aussi [en anglais](https://claude.ai/artifact/3ea4Yzkk6FggCwfZaRQv1h)).

Ce dépôt contient **seulement les outils et le code source du portage** : aucun fichier, graphisme ni musique du jeu d'origine.
Pour compiler, il faut le jeu d'origine et régénérer les données (voir plus bas).

## Crédits

- Jeu, graphismes et musiques d'origine : **CO2-PRO**. Tous les droits sur le jeu appartiennent à ses auteurs.
- Portage Mega Drive : MADevil, avec l'aide d'un assistant IA (Claude).
- [SGDK](https://github.com/Stephane-D/SGDK) (Stephane Dallongeville). `megadrive/src/drv_xgm2.s` et `son/pilote/` sont une version modifiée de son pilote sonore XGM2, `megadrive/src/dma_petit.c` de son module DMA.
- [NP2kai](https://github.com/AZO234/NP2kai), l'émulateur PC-98 qui a servi à observer l'original (nos modifications sont dans `outils/np2kai/modifs/`), [Unicorn](https://www.unicorn-engine.org/) et BizHawk.
- SEGA et Mega Drive sont des marques de SEGA.

## Fonctionnement

Le PC-98 a un processeur x86 et la Mega Drive un 68000 : le programme d'origine ne peut pas tourner sur la console. Le jeu a donc été réécrit en C et
en assembleur 68000, à partir de l'original désassemblé. Sa logique est comparée au programme PC-98 image par image, les deux tournant dans des émulateurs de processeur.
Graphismes, niveaux et musiques sont convertis depuis les fichiers d'origine par des scripts Python ; les musiques viennent d'un relevé de ce que le vrai pilote PC-98 écrit dans la puce sonore.

| Dossier | Contenu |
|---|---|
| `extraction/` | lecture des archives et images d'origine, désassembleur x86 |
| `emulation/` | mesures dans l'émulateur PC-98 |
| `megadrive/gen/` | convertisseurs : décors, sprites, tables du jeu, une routine d'affichage par image |
| `megadrive/src/` | le jeu (SGDK) : `main.c`, logique `jeu.c` et `logique_a.s`, moteur de sprites `affiche_a.s`, son `son.c` |
| `megadrive/sub/` | le programme exécuté par le processeur du Mega-CD |
| `megadrive/test/` | essais automatiques dans BizHawk, et dans Genesis Plus GX pour le Mega-CD |
| `oracle/` | l'original exécuté dans Unicorn, et la comparaison avec le portage |
| `son/` | musiques et bruitages, pilote XGM2 modifié |
| `outils/` | nos correctifs pour SGDK et NP2kai, outils pour les images disque PC-98 |

Les notes techniques détaillées sont dans [`megadrive/README.md`](megadrive/README.md).

## Compiler

- Windows, Git Bash, Python 3 avec `numpy`, `Pillow`, `unicorn` (et `scipy`, `capstone` pour certains outils d'analyse).
- Le jeu d'origine dans `sourcepc98/`.
- [SGDK 2.11](https://github.com/Stephane-D/SGDK) dans `outils/sgdk/`, puis, depuis ce dossier, `patch -p1 < ../sgdk_modifs/sgdk.patch`.
- La police PC-98 `FONT.ROM` dans `outils/np2kai/`, et les caractères spéciaux du jeu, `extraction/police.bin` et `police2.bin`, relevés dans NP2kai par `emulation/police.py` et `police2.py`.

1. Relevés des musiques, depuis `son/` : `python relever.py K` pour K de 0 à 14 (après `python extraction/archive.py`).
2. `bash megadrive/donnees.sh` convertit tout.
3. `bash megadrive/mk.sh` produit `megadrive/kotsujin.bin`.
