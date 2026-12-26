#!/bin/bash
# bash test/sauve.sh : partie a 60000 points et nom saisi, console eteinte, rallumee ; puis copie 1 abimee, puis les deux (valeurs de depart attendues)
P=$(cd "$(dirname "$0")/.." && pwd); W=$(cygpath -m "$P"); R="$P/test/res"; s() { echo $((0x$(grep -aE " $1([.]lto[^ ]*)?$" "$P/out/symbol.txt" | head -1 | cut -c1-8) & 0xFFFF)); }
export ETAT=$(s etat) JOU=$(s jou) F1708=$(s f1708) F1707=$(s f1707) SCORES=$(s scores) NIVEAU=$(s niveau) TESTDIR="$W/test/res/sauve_"; cd "$P/../outils/bizhawk"
for q in a b c d; do mkdir -p "$R/sauve_$q"; rm -f "$R/sauve_$q"/*.SaveRAM*; sed "s#\./SaveRAM#$W/test/res/sauve_$q#" "$P/test/cfg.ini" > "$R/sauve_$q.ini"; done
lance() { timeout 110 ./EmuHawk.exe --config="$W/test/res/sauve_$1.ini" --lua="$W/test/$2.lua" "$W/kotsujin.bin" >/dev/null 2>&1; }
CAS=2 lance a classe; echo "fin de partie :"; tail -3 "$R/sauve_classe2.txt" | head -2; ls -l "$R/sauve_a" | tail -n +2
python - "$W/test/res" <<'F'
import sys,glob,os,shutil
R=sys.argv[1]; f=glob.glob(R+'/sauve_a/*.SaveRAM')[0]; b=open(f,'rb').read(); n=os.path.basename(f); i=b.find(b'K'); pas=b.find(b'O',i)-i; print('fichier',len(b),'octets, debut',i,'pas',pas)
for q,c in (('b',()),('c',(0,)),('d',(0,1))):
    x=bytearray(b)
    for k in c: x[i+(512*k+60)*pas]^=0x15
    open(f'{R}/sauve_{q}/{n}','wb').write(x)
F
for q in b c d; do SORTIE="$W/test/res/sauve_$q.txt" lance $q sauve & done; wait
for q in "b rallumee" "c copie 1 abimee" "d les deux abimees"; do set -- $q; echo "== $q"; cat "$R/sauve_$1.txt"; done
# pendant l'acces, rien ne doit etre lu apres 0x200000 dans la ROM
"$P/../outils/sgdk/bin/objdump.exe" -d "$P/out/rom.out" | python -c "
import sys,re
n=0; f=''; F=[]
for l in sys.stdin:
    m=re.match(r'[0-9a-f]+ <(.*)>:',l)
    if m: f=m[1]
    if re.match(r'sauve([.]|$)',f):
        n+=1
        for q in re.findall(r'\\b([0-9a-f]{6,8})\\b',l.split('\\t')[-1]):
            if 0x200000<=int(q,16)<0x400000 and int(q,16)!=0x200001 and not 0x200001<=int(q,16)<0x201000: F.append(l.strip())
print('sauve :',n,'instructions,',len(F),'adresses apres 2 Mo',F)"
