"""Boulettes rondes (tama 0, 8x8) posees en cases du plan A pendant les boss. Lit src/sprites_d.c et src/sprites.bin (faits par sprites.py) ; ecrit :
  src/bal_tuiles.bin  tuiles a mettre en memoire video (retournements reunis)
  src/bal_points.bin  900 decalages (4 vues, y et x de -7 a 7), 64 octets : 8 longs a garder du dessous (F = vide), 8 longs de points ; pour composer deux boulettes dans une case
  src/boulettes.c/.h  BALC[vue*64+(y&7)*8+(x&7)] = quatre fois (tuile + retournements + 1, place dans bal_points / 8) ; 0 : case vide
  src/bal_couches.inc  par decalage : adresse des donnees et entree dans les huit lignes deroulees de bfait (affiche_a.s) : seules les lignes non vides sont composees"""
import re,os,json,numpy as np
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); J=json.load(open(R+'/gen/sprites.json')); s=open(R+'/src/sprites_d.c').read(); T=open(R+'/src/sprites.bin','rb').read()
def table(n): t=s[s.index(n):]; return t[:t.index('};')]
B=[tuple(map(int,x)) for x in re.findall(r'\{(\d+)UL,(\d+)\}',table('BLOCS[]'))]
P=[tuple(map(int,x)) for x in re.findall(r'\{(-?\d+),(\d+),(-?\d+),(\d+),0\}',table('PIECES[]'))]
VU=[tuple(map(int,x)) for x in re.findall(r'\{&PIECES\[(\d+)\],(\d+),(\d+)\}',table('VUES[]'))]
F=[]
for v in range(4):
    p,b4,n=VU[J['base'][0]+v]; y,tu,x,ta=P[p]; assert (n,ta,x,y)==(1,0,128,140),(n,ta,x,y); pos,nt=B[b4>>2]; assert nt==1
    q=T[pos:pos+32]; a=np.array([[q[i*4+j//2]>>(4 if j%2==0 else 0)&15 for j in range(8)] for i in range(8)],np.uint8)
    if tu>>11&1: a=a[:,::-1]
    if tu>>12&1: a=a[::-1]
    F.append(a)
def octets(t): return b''.join(bytes(int(l[i])<<4|int(l[i+1]) for i in (0,2,4,6)) for l in t)
def decale(a,oy,ox): z=np.zeros((22,22),np.uint8); z[7+oy:15+oy,7+ox:15+ox]=a; return z[7:15,7:15]
tu={}; TT=[]; pts=b''; ou={}; attr={}
for v in range(4):
    for oy in range(-7,8):
        for ox in range(-7,8):
            t=decale(F[v],oy,ox); ou[v,oy,ox]=len(pts); pts+=octets(np.where(t==0,15,0).astype(np.uint8))+octets(t)
            if not t.any(): attr[v,oy,ox]=0; continue
            for f,z in enumerate((t,t[:,::-1],t[::-1],t[::-1,::-1])):
                if z.tobytes() in tu: attr[v,oy,ox]=(tu[z.tobytes()]+1)|f<<11; break
            else: tu[t.tobytes()]=len(TT); attr[v,oy,ox]=len(TT)+1; TT.append(t)
C=[]
for v in range(4):
    for y in range(8):
        for x in range(8):
            r=[]
            for oy,ox in ((y,x),(y,x-8),(y-8,x),(y-8,x-8)): r+=[attr[v,oy,ox],ou[v,oy,ox]>>3] if oy>-8 and ox>-8 else [0,0]
            C.append('{'+','.join(map(str,r))+'}')
assert len(pts)==57600
open(R+'/src/bal_tuiles.bin','wb').write(b''.join(octets(t) for t in TT)); open(R+'/src/bal_points.bin','wb').write(pts)
open(R+'/src/boulettes.c','w',newline='\n').write('/* genere par gen/boulettes.py */\n#include "boulettes.h"\nconst U16 BALC[256][8]={'+',\n'.join(C)+'};\n')
open(R+'/src/boulettes.h','w',newline='\n').write(f'/* genere par gen/boulettes.py */\n#ifndef BOULETTES_H\n#define BOULETTES_H\n#include "jeu.h"\n#define BAL_N {len(TT)}   /* tuiles de bal_tuiles.bin */\nextern const U8 BAL_TUILES[],BAL_POINTS[]; extern const U16 BALC[256][8];\n#endif\n')
print(len(TT),'tuiles de boulettes')
L=[]
for i in range(900):
    l=[k for k in range(8) if any(pts[i*64+32+k*4:i*64+36+k*4])] or [7]
    if l[0]==0 and l[-1]<7: L.append(f'    .long BAL_POINTS+{i*64+4*(l[-1]+1)},bfb+{6*(7-l[-1])}')   # de la derniere a la premiere
    else: L.append(f'    .long BAL_POINTS+{i*64+4*l[0]},bfa+{6*l[0]}')
open(R+'/src/bal_couches.inc','w',newline='\n').write('\n'.join(L)+'\n')
