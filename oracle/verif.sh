#!/bin/bash
# bash verif.sh : etat, dessins ET empreintes des sprites (contre empreintes_c.txt, version C de reference), sur les 13 references, 2400 images
cd "$(dirname "$0")"; L=1 bash tout.sh 2400 | sed 's/fin de la reference, //' | cut -c1-260 > e.txt; k=$(grep -o "empreinte sprites ........" e.txt | md5sum); r=$(grep -o "empreinte sprites ........" empreintes_c.txt | md5sum)
n=$(grep -c "images identiques.*empreinte" e.txt); echo "$n references sur 13"; [ $n = 13 ] && [ "$k" = "$r" ] && echo "empreintes egales" || { echo "EMPREINTES DIFFERENTES"; paste -d'\n' <(cut -c1-160 e.txt) <(cut -c1-160 empreintes_c.txt); }
k=$(grep -c "differents : 0" e.txt); echo "dessins identiques : $k sur 13"; grep -v "differents : 0" e.txt | cut -c1-300
