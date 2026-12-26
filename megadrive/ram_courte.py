"""ram_courte.py table_des_symboles : les variables lues en adressage court par src/*.s doivent etre au-dessus de FF8000 (l'editeur de liens ne le signale pas)"""
import sys
CH='decor_carte gros_masque eto_masque fum_masque bout_masque ecl_masque deb_masque plein_d plein_g perdus0 aff_perdus aff_manques cadres th tw ty tx pat defilpx balact ballib rang f1708 jou niveau etolib etoact image debact deblib eto_tuile fum_tuile satp neto temps aniv bl'.split(); S={}
for l in open(sys.argv[1]):
    p=l.split()
    if len(p)>=3 and p[1] in 'bBdD': S[p[2]]=int(p[0],16)&0xFFFFFF
e=[n for n in CH if S.get(n,0)<0xFF8000]
if e: print('error: ADRESSAGE COURT IMPOSSIBLE :',e); sys.exit(1)
