"""film.py : couches precalculees de l'ouverture (toujours identique) -> ../megadrive/src/film.bin, film_t.bin, film.h
Images 560 a 799 : vaisseaux de droite ; a partir de 881 : croiseur (alors immobile) et explosions. Ces objets sont retires de la table des sprites et poses en cases du plan A.
Le portage est execute (compile68.sh d'abord) : l'ordre et le rang exacts des sprites viennent de lui. Chaque image est ensuite recomposee (cases + sprites restants) et comparee au dessin complet."""
import sys,struct,io,contextlib,collections,numpy as np
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import UC_M68K_REG_A4,UC_M68K_REG_A7
NB=1256; F0=560; BASE=0; CAP=420; PAR=90
ARGS=sys.argv[1:]; sys.argv=['compare.py','niv0',str(NB)]; S=open('compare.py',encoding='utf8').read(); x="m.appel('jeu_image'); m.appel('jeu_anime')"
u4=lambda b:struct.unpack('>I',b)[0]; IMG=[]; CUR=[]; PXC={}
def pix(m,k,v):
    if (k,v) in PXC: return PXC[k,v]
    d=m.lire('IM',58,58*k); ax,ay=struct.unpack('>hh',d[18:22]); nv=d[14]; pv=u4(d[30:34]); w=min(v,nv); p,b4,n=struct.unpack('>IHH',m.u.mem_read(pv+8*w,8)); pos,nt=struct.unpack('>IH',m.u.mem_read(m.sym['BLOCS']+6*(b4>>2),6)); T=bytes(m.u.mem_read(m.sym['SPR_TUILES']+pos,nt*32)); L=[]
    for i in range(n):
        y,tu,x_,ta=struct.unpack('>hHhH',m.u.mem_read(p+8*i,8)); L.append((x_-128,y-140,peint(T,tu,ta>>8)))
    PXC[k,v]=(ax,ay,L); return PXC[k,v]
def peint(T,tu,t):
    w,h=(t>>2&3)+1,(t&3)+1; g=np.zeros((h*8,w*8),np.uint8); tn=tu&2047; A=np.frombuffer(T,np.uint8)
    for cx in range(w):
        for cy in range(h):
            q=A[(tn+cx*h+cy)*32:][:32].reshape(8,4); g[cy*8:cy*8+8,cx*8:cx*8+8]=np.stack([q>>4,q&15],2).reshape(8,8)
    if tu>>11&1: g=g[:,::-1]
    if tu>>12&1: g=g[::-1]
    return g
def crochet(u,ad,t,m):
    sp=u.reg_read(UC_M68K_REG_A7); im,ob=struct.unpack('>II',u.mem_read(sp+4,8)); a4=u.reg_read(UC_M68K_REG_A4); s=u4(m.lire('sat',4)); a4=a4 if s<=a4<=s+640 else u4(m.lire('satp',4)); CUR.append((a4-s)//8)
def avant(m,n):
    if n==0: m.u.hook_add(UC_HOOK_CODE,crochet,m,m.sym['note'],m.sym['note'])
    CUR.clear(); BAL.update({(t,b) for t,b in []}); LOG.append(None)
BAL=set(); LOG=[]
def apres(m,n):
    s=u4(m.lire('sat',4)); ns=(u4(m.lire('satp',4))-s)//8; k=m.u16('njrn'); J=[struct.unpack('>hhHH',m.lire('journal',8*k)[8*i:8*i+8]) for i in range(k)]; assert len(CUR)>=k or k==0,(n,len(CUR),k)
    J=[q for q in J if not 31<=q[2]<36]; C=CUR[:]; assert len(C)==len(J),(n,len(C),len(J)); O=[]
    for i,(x_,y,im,v) in enumerate(J):
        ax,ay,L=pix(m,im,v); fin=C[i+1] if i+1<len(C) else ns; O.append((im,(x_-ax)>>6,(y-ay)>>6,v,C[i],fin,L))
    IMG.append((n,m.u16('image')-1,ns,O))
S=S.replace(x,"AVANT(m,n); "+x+"; APRES(m,n)").replace("if im<cr or e.oct('c',0xAE10,1)[0]!=255:","if im<cr:").replace("636,900-FUM_","690,810"); o=io.StringIO()
with contextlib.redirect_stdout(o): exec(compile(S,'c','exec'),{'__name__':'__main__','APRES':apres,'AVANT':avant})
print([l for l in o.getvalue().splitlines() if 'niveau' in l][0][:120]); print(len(IMG),'images, compteur',IMG[0][1],'a',IMG[-1][1]); assert all(i==n for n,i,_,_ in IMG)
def choisi(n,ob):
    im,a,b=ob[:3]
    if 776<=n<792: return im in(242,246,303)   # le robot et ses eclairs
    if 560<=n<800: return im in(249,250) and a>=170 and b>=70
    return n>=881 and im in(86,87,88,247,248)
def octets(q): return bytes((q[:,0::2]<<4|q[:,1::2]).astype(np.uint8).tobytes())
vide=lambda:np.zeros((328,352),np.uint8)
def met(P,a,b,g):
    if a<=-60 or b<=-60 or a>=280 or b>=256: return
    z=P[64+b:64+b+g.shape[0],64+a:64+a+g.shape[1]]; g=g[:z.shape[0],:z.shape[1]]; z[g>0]=g[g>0]
# 1. couches
COU={}; REST={}; bad=collections.Counter(); ex=[]; plein=[]
for n,_,ns,O in IMG:
    if n<F0: continue
    P=vide(); film=[q for q in O if choisi(n,q)]
    for q in reversed(film):
        for a,b,g in reversed(q[6]): met(P,q[1]+a,q[2]+b,g)
    COU[n]=P[64:264,64:288].copy(); prem=next((i for i,q in enumerate(O) if choisi(n,q)),None); haut=n>=881 or 776<=n<792
    K=O[prem][4] if haut and prem is not None else 0; D=[]
    for q in film:
        if q[4]==q[5]: continue
        if D and D[-1][1]==q[4]: D[-1][1]=q[5]
        else: D.append([q[4],q[5]])
    REST[n]=(ns,K,D,haut)
    # verification : ordre complet contre (bas : sprites, cases, haut) ; au bord gauche, ce que le masque cache ne compte pas
    A=vide(); B=vide()
    for q in reversed(O):
        for a,b,g in reversed(q[6]): met(A,q[1]+a,q[2]+b,g)
    reste=[(i,q) for i,q in enumerate(O) if not choisi(n,q)]
    if haut:
        for i,q in reversed(reste):
            if prem is not None and i<prem: continue
            for a,b,g in reversed(q[6]): met(B,q[1]+a,q[2]+b,g)
        met(B,0,0,COU[n])
        for i,q in reversed(reste):
            if prem is None or i>=prem: continue
            for a,b,g in reversed(q[6]): met(B,q[1]+a,q[2]+b,g)
    else:
        met(B,0,0,COU[n])
        for i,q in reversed(reste):
            for a,b,g in reversed(q[6]): met(B,q[1]+a,q[2]+b,g)
    d=int((A[64:264,64:288]!=B[64:264,64:288]).sum())
    if d: bad[n]=d
    l=np.full(200,32); c=np.ones(200)
    for i,q in reste:
        for a,b,g in q[6]:
            X,Y=q[1]+a,q[2]+b
            if X<=-32 or X>=224 or Y>=200 or Y+g.shape[0]<=0: continue
            l[max(Y,0):Y+g.shape[0]]+=g.shape[1]; c[max(Y,0):Y+g.shape[0]]+=1
    if l.max()>320 or c.max()>20: plein.append(n)
print('points differents :',sum(bad.values()),'sur',len(bad),'images',list(bad.items())[:8]); print('images encore saturees :',plein)
if '-v' in ARGS:
    for n in sorted(bad,key=lambda q:-bad[q])[:3]+list(bad)[:1]+[q for q in bad if q>=881][:2]: print(n,bad[n],'')
# 2. tuiles : chaque contenu vit de sa premiere a sa derniere image, envoi avance si l'image en a trop
N=sorted(COU); CEL={}; use={}
for n in N:
    d={}
    for cy in range(25):
        for cx in range(28):
            q=COU[n][cy*8:cy*8+8,cx*8:cx*8+8]
            if q.any(): t=octets(q); d[cy*32+cx]=t; use.setdefault(t,[]).append(n)
    CEL[n]=d
VIE=[]   # (debut, fin, contenu) ; un trou de plus de 24 images : nouvel envoi
for t,L in use.items():
    L=sorted(set(L)); a=p=L[0]
    for q in L[1:]:
        if q-p>24: VIE.append([a,p,t]); a=q
        p=q
    VIE.append([a,p,t])
par={n:[] for n in range(F0-60,NB+1)}
for v in VIE: par[v[0]].append(v)
for n in sorted(par,reverse=True):
    while len(par[n])>PAR: v=par[n].pop(); par[n-1].append(v); v[0]=n-1
deb=min(n for n in par if par[n]); lib=[-1]*CAP; EN={}; SLOT={}; T=b''; toff={}; mr=0
for n in range(deb,NB):
    L=par[n]; free=[i for i in range(CAP) if lib[i]<n-0]; assert len(free)>=len(L),(n,len(free),len(L)); r=[]; i=0
    # plages libres les plus longues d'abord
    runs=[]; 
    for f in free:
        if runs and runs[-1][0]+runs[-1][1]==f: runs[-1][1]+=1
        else: runs.append([f,1])
    k=0; besoin=len(L); g=[q for q in runs if q[1]>=besoin]; runs=[min(g,key=lambda q:q[1])] if g else sorted(runs,key=lambda q:-q[1])
    toff[n]=len(T)
    for f,c in runs:
        if k==len(L): break
        c=min(c,len(L)-k); r.append((f,c))
        for j in range(c): v=L[k+j]; lib[f+j]=v[1]; SLOT.setdefault(v[2],[]).append((v[0],v[1],f+j)); T+=v[2]
        k+=c
    EN[n]=r; mr=max(mr,len(r))
# 3. cases qui changent
def case(n,t): return next(s for a,b,s in SLOT[t] if a<=n<=b)
import re; TD=2+int(re.search(r'define PANNEAU_N (\d+)',open('../megadrive/src/donnees.h',encoding='utf8').read())[1])   # T_DECOR de main.c
REC=b''; IDX=[]; prev={}; mc=0
EN[NB]=[]; toff[NB]=len(T)
for n in range(deb,NB+1):   # la derniere fiche ne fait qu'effacer
    d={c:case(n,t) for c,t in CEL.get(n,{}).items()}; h=REST.get(n,(0,0,[],False)); pr=0xC000 if h[3] else 0x4000; cur={c:(s,pr) for c,s in d.items()}
    ch=[(0x4000+2*c,cur[c][1]|(TD+cur[c][0]) if c in cur else 0) for c in sorted(set(cur)|set(prev)) if cur.get(c)!=prev.get(c)]; prev=cur; mc=max(mc,len(ch)); occ=[0]*25
    for c in cur: occ[c>>5]|=1<<(c&31)
    b=struct.pack('>HHH',h[0],h[1],len(h[2]))+b''.join(struct.pack('>HH',*q) for q in h[2])+struct.pack('>H',len(EN[n]))+b''.join(struct.pack('>HH',*q) for q in EN[n])+struct.pack('>25I',*occ)+struct.pack('>H',len(ch))+b''.join(struct.pack('>HH',*q) for q in ch)
    IDX.append((len(REC),toff[n])); REC+=b
tete=b''.join(struct.pack('>II',a+8*len(IDX),b) for a,b in IDX)
open('../megadrive/src/film.bin','wb').write(tete+REC); open('../megadrive/src/film_t.bin','wb').write(T)
open('../megadrive/src/film.h','w',newline='\n').write(f'/* genere par oracle/film.py */\n#ifndef FILM_H\n#define FILM_H\n#define FILM_DEB {deb}\n#define FILM_FIN {NB}\n#define FILM_N {CAP}   /* tuiles, au debut des places du decor */\nextern const U8 FILM_T[]; extern const U32 FILM[];\n#endif\n')
print('film',deb,'a',NB,':',len(T)//1024,'Ko de tuiles,',len(REC)//1024,'Ko de cases ; au plus',max(len(v) for v in par.values()),'tuiles,',mr,'envois,',mc,'cases par image')
