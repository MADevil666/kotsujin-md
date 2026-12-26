"""Passages ou le decor visible tient dans les places que les boulettes laissent (N_DECOR - BAL_N - MAXCOMP) : src/places.c, par niveau, des paires de rangees [debut, fin[, puis 0xFFFF"""
import re,os,struct
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src'); L=lambda f:open(os.path.join(R,f),encoding='utf8').read()
RANGS=27; n=lambda f,k:int(re.search(r'define +'+k+r' +\(?(\d+)',L(f))[1]); PLACES=n('main.c','N_DECOR')-n('boulettes.h','BAL_N')-n('affiche.h','MAXCOMP')-4; MIN=60; AVANT=8   # AVANT : rangees pour rendre les places a temps
t=L('donnees.c'); t=t[t.index('NIVEAUX[8]'):]; Q=re.findall(r'DECORS\+(\d+),\(const U16\*\)\(CARTES\+(\d+)\)',t); C=open(os.path.join(R,'cartes.bin'),'rb').read(); O=[]
for niv in range(8):
    S=[]
    if niv in range(1,8) and niv!=6:
        b=int(Q[niv][1]); m=struct.unpack('>32768H',C[b:b+65536]); ok=[len({v&1023 for v in m[r*28:(r+RANGS)*28]})<=PLACES for r in range(1170-RANGS)]; r=0
        while r<len(ok):
            if not ok[r]: r+=1; continue
            f=r
            while f<len(ok) and ok[f]: f+=1
            e=f if f==len(ok) else f-AVANT
            if e-r>=MIN: S+=[r,2000 if f==len(ok) else e]
            r=f
        print('niveau',niv,'boulettes au plan, rangees',S,'%.0f %%'%(100*sum(min(y,len(ok))-x for x,y in zip(S[::2],S[1::2]))/len(ok)))
    O.append(S+[0xFFFF])
w=max(map(len,O)); open(os.path.join(R,'places.c'),'w',newline='\n').write('/* genere par gen/places.py */\n#include "places.h"\nconst U16 BAL_RANGEES[8][%d]={'%w+',\n'.join('{'+','.join(map(str,s))+'}' for s in O)+'};\n')
open(os.path.join(R,'places.h'),'w',newline='\n').write('/* genere par gen/places.py */\n#ifndef PLACES_H\n#define PLACES_H\n#include "jeu.h"\nextern const U16 BAL_RANGEES[8][%d];\n#endif\n'%w)
