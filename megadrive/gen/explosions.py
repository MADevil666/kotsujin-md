"""Explosions 86 a 88 (baku.001 a .003) posees en cases du plan A, avec les tuiles du cache des sprites : toutes les pieces d'une vue sont alignees de 8 en 8.
Lit src/sprites_d.c et src/sprites.bin ; ecrit src/explos.c et .h : par vue, le bloc, le coin (points) et les cases {rang de case, tuile et retournements}, cases vides otees"""
import re,os,json
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); J=json.load(open(R+'/gen/sprites.json')); s=open(R+'/src/sprites_d.c').read(); T=open(R+'/src/sprites.bin','rb').read()
def table(n): t=s[s.index(n):]; return t[:t.index('};')]
B=[tuple(map(int,x)) for x in re.findall(r'\{(\d+)UL,(\d+)\}',table('BLOCS[]'))]
P=[tuple(map(int,x)) for x in re.findall(r'\{(-?\d+),(\d+),(-?\d+),(\d+),0\}',table('PIECES[]'))]
V=[tuple(map(int,x)) for x in re.findall(r'\{&PIECES\[(\d+)\],(\d+),(\d+)\}',table('VUES[]'))]
C=[]; VV=[]; IMS=[]
for k in (86,87,88):
    vs=V[J['base'][k]:J['base'][k+1]]; pre=len(VV); box=[999,-999,999,-999]; mx=0
    for p,b4,n in vs:
        pos,nt=B[b4>>2]; Q=[P[p+i] for i in range(n)]; ox=min(q[2] for q in Q)-128; oy=min(q[0] for q in Q)-140; c={}
        for y,tu,x,ta in reversed(Q):                    # la premiere piece est devant
            w,h=(ta>>2&3)+1,(ta&3)+1; assert (x-128-ox)%8==0==(y-140-oy)%8 and tu<0x2000
            box=[min(box[0],x-128),max(box[1],x-128+8*w),min(box[2],y-140),max(box[3],y-140+8*h)]
            for i in range(w):
                for j in range(h):
                    t=(tu&0x7FF)+i*h+j
                    if not any(T[pos+32*t:pos+32*t+32]): continue
                    cx=(x-128-ox)//8+(w-1-i if tu&0x800 else i); cy=(y-140-oy)//8+(h-1-j if tu&0x1000 else j)
                    assert (cx,cy) not in c,('pieces superposees',k); c[cx,cy]=(tu&0x1800)|t
        VV.append((len(C),b4,len(c),ox,oy)); C+=[(y*64+x*2)<<16|t for (x,y),t in sorted(c.items(),key=lambda z:(z[0][1],z[0][0]))]; mx=max(mx,len(c))
    IMS.append((pre,len(vs)-1,mx,*box))
open(R+'/src/explos.h','w',newline='\n').write('''/* genere par gen/explosions.py */
#ifndef EXPLOS_H
#define EXPLOS_H
#include "jeu.h"
typedef struct { const U32 *c; U16 bloc4,n; S16 ox,oy; } EXPV;        /* cases, bloc x 4, nombre, coin en points */
typedef struct { U16 vue,nv,max; S16 x0,x1,y0,y1; } EXPI;            /* premiere vue, derniere, cases au plus, cadre de toutes les vues */
extern const EXPV EXP_V[]; extern const EXPI EXP_I[3];
#endif
''')
open(R+'/src/explos.c','w',newline='\n').write('/* genere par gen/explosions.py */\n#include "explos.h"\nstatic const U32 C[]={'+','.join(map(hex,C))+'};\nconst EXPV EXP_V[]={'+','.join('{C+%d,%d,%d,%d,%d}'%v for v in VV)+'};\nconst EXPI EXP_I[3]={'+','.join('{'+','.join(map(str,i))+'}' for i in IMS)+'};\n')
print(IMS,[v[2:] for v in VV],len(C)*4,'octets')
