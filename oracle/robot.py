"""robot.py ETAT TARME TSUB RANG NOM [N] : l'original joue par un robot qui vise les ennemis, ramasse les bonus et lance des bombes (les touches enregistrees touchent peu d'ennemis, beaucoup de comportements n'etaient jamais compares).
Sorties : ref/NOM.pkl, ref/dessins_NOM.pkl, ref/debut_NOM.bin, ref/trace_NOM.bin (touches), couv/NOM.txt. Ensuite : compare.py NOM"""
import sys,pickle,time,os,zlib,random
from pc98 import *
from reference import PLAGES
K,TA,TS,RG,NOM=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; N=int(sys.argv[6]) if len(sys.argv)>6 else 10500
p=PC98(); p.reprend(pickle.load(open(f'etats/{K}.pkl','rb'))); p.wb(0x1707,p.rb(0x1707)|1); p.ww(0x43C2,RG); p.ww(0x9E55,p.rw(0x10000-0x628A+RG)); p.u.mem_write(BASE+0x2CF0+0x4A,bytes([6,3,TA,TS]))
if p.rw(0xFB29)==6: p.ww(0x99C8,0x26)   # vitesse des boulettes heritee du niveau 5 (ACDD) ; l'etat niv6 n'y est pas passe
TCH=[0]
if os.environ.get('MORTEL'):   # le robot peut mourir ; valeur : vaisseaux de reserve. Vraie partie (ni demo ni enregistrement) : les touches passent par la routine du clavier (4946 ou 4959)
    p.wb(0x1707,p.rb(0x1707)&~0xC1|(os.environ['MORTEL']=='invincible')); p.wb(0x2D3F,2 if p.rb(0x1707)&1 else int(os.environ['MORTEL'])); [p.a(x,lambda:p.ret(TCH[0])) for x in(0x4946,0x4959)]; p.a(0x3D21,p.u.emu_stop)   # CONTINUE ? : fin
open(f'ref/debut_{NOM}.bin','wb').write(p.lire(0,0x10000)+p.es(0,0x10000)); L=[]; Z=[]; D=[]; T=bytearray(); B={}; t=time.time(); rnd=random.Random(NOM); cap=[0,0]
if os.environ.get('COUV'): p.u.hook_add(UC_HOOK_BLOCK,lambda u,a,n,d:B.__setitem__(a,n))
s16=lambda v:v-65536 if v>32767 else v
def pilote(n):
    px,py=struct.unpack('<HH',p.lire(0x2CF0,4)); py=s16(py); occ=p.lire(0x6AE8,128); E=p.lire(0x6B68,128*0x30); best=None; o=None
    for i in range(128):
        if occ[i]==255: continue
        x,y=struct.unpack_from('<hh',E,0x30*i); vie,=struct.unpack_from('<h',E,0x30*i+0x14); f1,=struct.unpack_from('<H',E,0x30*i+0x1E)
        if f1&0x100 or not 0<=x<=0x3800: continue
        if f1&0x400 or f1==0x2000:
            if 0x400<y<0x3000 and f1&0x400: o=(x,y)
            continue
        if f1&0x2000 or y<0x100 or y>py-0x200: continue
        k=abs(x-px)+(0x3000-y)//3
        if best is None or k<best[0]: best=(k,x,y)
    b=0x10 if n%4<3 else 0
    if o: tx,ty=o
    elif best: tx,ty=best[1],min(0x2F00,best[2]+0x1600)
    else: tx,ty=0x1C00+(n//200%3-1)*0xA00,0x2C00
    if tx>px+0x60: b|=8
    elif tx<px-0x60: b|=4
    if ty>py+0x80: b|=2
    elif ty<py-0x80: b|=1
    if n%700>695: b|=0x20
    return b
def f(s,n):
    L.append(b''.join(s.lire(a,m) if q=='c' else s.es(a,m) for q,a,m in PLAGES)); D.append(s.dessin); s.dessin=[]
    if len(L)==500: Z.append(zlib.compress(b''.join(L),1)); L.clear()
    b=pilote(n); T.append(b); TCH[0]=b; s.u.mem_write((s.rw(0x16EE)<<4)+s.rw(0x16EC),bytes([b]))
    if os.environ.get('MORTEL')=='invincible' and s.rw(0xFB29)!=6:   # 200 images apres la mort du boss, la suite n'est pas comparee (niveau 6 : deux parties, on continue)
        cap[0]=cap[0]+1 if s.rb(0xAE10)!=255 else 0
        if cap[0]>200: return False
    return n<N and not s.rb(0x170B)&0x7F
p.images(f,1500); tete={}
for d in D[1:]:
    for o in d: tete[o[0]<<16|o[1]]=p.tete(o[0],o[1])
if L: Z.append(zlib.compress(b''.join(L),1))
pickle.dump(dict(n=p.n,taille=sum(n for _,_,n in PLAGES),z=Z),open(f'ref/{NOM}.pkl','wb')); pickle.dump((D,tete),open(f'ref/dessins_{NOM}.pkl','wb')); open(f'ref/trace_{NOM}.bin','wb').write(T+bytes(4))
if B: open(f'couv/{NOM}.txt','w').write('\n'.join(f'{a-BASE:x} {n}' for a,n in sorted(B.items()) if 0<=a-BASE<65536))
print(NOM,p.n,'images %.0fs'%(time.time()-t),'niveau',p.rw(0xFB29),'pos',p.rw(0x1702),'score',p.rw(0x2D04)|p.rw(0x2D06)<<16,'fin %02x'%p.rb(0x170B),'ae10 %02x'%p.rb(0xAE10))
