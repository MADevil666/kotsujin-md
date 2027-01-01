"""cd_voyants.py [NIVEAU] : voyants du Mega-CD (variable voy de sub.c, la valeur envoyee en FF8000, que l'emulateur ne garde pas ; bit 1 READY, bit 0 ACCESS).
Sans niveau : une partie ou le vaisseau est touche (bouclier pose ici), avec une pause pendant un clignotement. Avec : le niveau entier, boss affaibli ici des qu'il apparait"""
import sys; sys.path.insert(0,'test'); from gpgx import *
from itertools import groupby
S=symboles('.'); a=S['etat']; T={l.split()[2]:int(l.split()[0],16) for l in open('out/sub/sub.sym') if len(l.split())==3}; sb=open('out/sub/sub.bin','rb').read()
j=Jeu('kotsujin.bin',True,'voy'+''.join(sys.argv[1:])); j.trames(120); b=[x-0x14000 for x in memoire_sub(sb[0x4000:0x4100])]
def o(ad): return C.string_at(b[-1]+(ad^1),1)[0]
voy=lambda: o(T['voy'])
JOU=T['jou']; MORT,BOUC,VIES=JOU+32,JOU+43,JOU+31
print('copies de la memoire',len(b),': ouverture, voyants =',voy())
while j.r(a+12)!=3: j.presse('START')
print('titre, voyants =',voy()); j.trames(30)
def bilan(L):
    R=[(g[0][0],g[-1][0],k) for k,g in ((k,list(g)) for k,g in groupby(L,lambda e:e[1]))]; i=0
    while i<len(R):
        if R[i][2]==3: i+=1; continue
        d=R[i][0]; q=0
        while i<len(R) and (R[i][2]!=3 or R[i][1]-R[i][0]<6): q+=R[i][2]!=3; f=R[i][1]; v=R[i][2] if R[i][2]!=3 else v; i+=1
        print('  %s : %d clignotements, images %d a %d'%({2:'ACCESS',1:'READY',0:'les deux'}[v],q,d,f))
if len(sys.argv)>1:
    n=int(sys.argv[1]); j.w(a+48,1)
    while j.r(a)<20: j.trames()
    j.w(a+34,1234); j.w(a+36,777); j.w(a+38,39000); j.w(a+32,n)
    while j.r(a)>=20: j.trames()
    m=lambda ad: o(ad)<<8|o(ad+1); im=0; L=[]; E=T['enn']; t=0; vu=0; fin=0; TAILLE,VIE,F1=56,22,34     # ENN de jeu.h
    while t<48000 and not(fin and t>fin+400):
        j.trames(); t+=1
        for k in range(128):
            e=E+k*TAILLE
            if o(e+F1)&8 and 1<m(e+VIE)<0x8000: vu=vu or j.r(a) or 1; C.memset(b[-1]+(e+VIE),1,1); C.memset(b[-1]+(e+VIE+1),0,1)
        if j.r(a)!=im: im=j.r(a); L.append((im,voy()))
        if not fin and o(T['f170a'])&1: fin=t; print('niveau',n,': boss vu a',vu,', explose a',im,'; objets f1&800 ou f2&800 (op, f1, f2, vie, id) :',[(hex(o(E+k*56+27)),hex(m(E+k*56+34)),hex(m(E+k*56+36)),m(E+k*56+22),m(E+k*56+46)) for k in range(128) if m(E+k*56+46) and (o(E+k*56+34)|o(E+k*56+36))&8])
    bilan(L); raise SystemExit
j.presse('START')
while not(j.r(a+12)==2 and j.r(a)>60): j.trames()
C.memset(b[-1]+(BOUC^1),1,1); im=j.r(a); L=[]; pause=0
for _ in range(2500):
    j.trames()
    if j.r(a)!=im: im=j.r(a); L.append((im,voy()))
    if not pause and voy()==2:
        pause=1; j.joy.add(B['START']); j.trames(3); j.joy.discard(B['START']); j.trames(30); V=[]
        for _ in range(60): j.trames(); V.append((j.r(a),voy()))
        print('pause pendant le clignotement : image, voyants',set(V)); j.presse('START')
bilan(L); print('a la fin (CONTINUE) : image',j.r(a),'voyants',voy())
