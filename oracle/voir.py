"""voir.py DEMO IMAGE CLE.. : montre l'etat de l'original a une image (cles e64, t12, joueur...)"""
import sys
ARG_=sys.argv[:]; sys.argv=ARG_[:2]
from compare import *
n=int(ARG_[2])
for i in(n-1,n):
    e=etat_ref(ref[i]); print('image',i); [print('  ',k,e.get(k)) for k in (ARG_[3:] or e) for k in ([k] if k!='tirs' else [x for x in e if x[0]=='t' and x[1].isdigit()])]
