"""boss.py REF DEBUT FIN : pendant un boss, sprites demandes et place par ligne (320 points, 20 sprites), par famille ; ce qui deborderait encore si les boulettes, ou le boss, passaient dans un plan"""
import sys,struct,collections,numpy as np
nom,A,B=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); sys.argv=['compare.py',nom,str(B)]
S=open('compare.py',encoding='utf8').read(); x="m.appel('jeu_image'); m.appel('jeu_anime')"
ACC=[]; IMC={}; TAI=collections.Counter(); GR=collections.Counter(); GN=collections.Counter()
def vues(m,k):
    if k not in IMC:
        d=m.lire('IM',58,58*k); ax,ay=struct.unpack('>hh',d[18:22]); nv=d[14]; pv,=struct.unpack('>I',d[30:34]); V=[]
        for v in range(nv+1):
            p,b,n=struct.unpack('>IHH',m.u.mem_read(pv+8*v,8)); V.append([struct.unpack('>hHhH',m.u.mem_read(p+8*i,8)) for i in range(n)])
        IMC[k]=(ax,ay,V)
    return IMC[k]
def fam(k): return 'boulettes' if k<13 else 'debris' if k<21 else 'impacts' if k<29 else 'joueur' if k<31 else 'etoiles' if k<36 else 'tirs' if 38<=k<85 else 'ennemis'
def apres(m,n):
    if n<A: return
    k=m.u16('njrn'); J=struct.unpack(f'>{4*k}H',m.lire('journal',8*k)); L=[]
    for i in range(k):
        x0,y0,im,v=J[4*i:4*i+4]; f=fam(im)
        if f=='etoiles' or im==38+32: continue
        ax,ay,V=vues(m,im); s=lambda q:q-65536 if q>32767 else q
        if v>=len(V): v=len(V)-1
        X=((s(x0)-ax)>>6); Y=((s(y0)-ay)>>6)
        for (py,tu,px,ta) in V[v]:
            t=ta>>8; w,h=8*((t>>2&3)+1),8*((t&3)+1); a,b=X+px-128,Y+py-140
            if a<=-w or a>=224 or b<=-h or b>=200: continue
            L.append((f,im,a,b,w,h))
    ACC.append(L)
S=S.replace(x,x+"; APRES(m,n)")
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(compile(S,'c','exec'),{'__name__':'__main__','APRES':apres})
def charge(L,sauf):
    p=np.zeros(200,int); c=np.zeros(200,int); n=0
    for f,im,a,b,w,h in L:
        if sauf(f,im): continue
        n+=1; p[max(b,0):b+h]+=w; c[max(b,0):b+h]+=1
    return n,int(p.max()),int(c.max())
par=collections.Counter()
for L in ACC:
    for f,im,a,b,w,h in L: par[f]+=1; GR[im]+=(f=='ennemis')*w*h; GN[im]+=(f=='ennemis'); TAI[(f,w,h)]+=1
N=len(ACC); print('==',nom,'images',A,'a',A+N,'| sprites par image :',' '.join(f'{f} {c/N:.1f}' for f,c in par.most_common()))
gros=[i for i,_ in GR.most_common(6)]; print('   plus grosses pieces (image : sprites/image, surface moyenne en 32x32) :',' '.join(f'{i}:{GN[i]/N:.1f}/{GR[i]/N/1024:.1f}' for i in gros))
for f in('ennemis','boulettes'):
    T=[(c,w,h) for (g,w,h),c in TAI.items() if g==f]; T.sort(reverse=True); t=sum(c for c,_,_ in T) or 1; print('   tailles',f,' '.join(f'{w}x{h} {100*c//t}%' for c,w,h in T[:7]))
g1=gros[0]
for t,s in(('tout',lambda f,i:0),('sans boulettes',lambda f,i:f=='boulettes'),(f'sans la plus grosse piece ({g1})',lambda f,i:i==g1),(f'sans les 3 plus grosses',lambda f,i:i in gros[:3]),('sans boulettes ni la plus grosse',lambda f,i:f=='boulettes' or i==g1),('sans tirs du joueur',lambda f,i:f=='tirs'),('sans explosions ni debris',lambda f,i:f in('debris','impacts')),('sans grosses explosions (86 a 88)',lambda f,i:86<=i<=88),('sans boulettes ni grosses explosions',lambda f,i:f=='boulettes' or 86<=i<=88)):
    R=[charge(L,s) for L in ACC]; print(f'   {t:38} ligne pleine {100*sum(p>320 or c>20 for n,p,c in R)/N:5.1f} % des images ; plus de 80 sprites {100*sum(n>80 for n,p,c in R)/N:5.1f} %')
G=[sum(86<=i<=88 for f,i,*_ in L) for L in ACC]; print(f'   grosses explosions : {sum(G)/N:.1f} sprites par image, presentes dans {100*sum(g>0 for g in G)/N:.0f} % des images')
