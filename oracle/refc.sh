#!/bin/bash
# bash refc.sh : refait empreintes_c.txt avec la version C de l'affichage (a relancer si les donnees ou l'ordre de dessin changent)
cd "$(dirname "$0")"; OPT=-DREFC bash tout.sh 2400 2>&1 | grep "empreinte\|rror" > empreintes_c.txt; grep -c empreinte empreintes_c.txt
