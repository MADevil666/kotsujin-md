"""sprites.py : les 444 images -> tuiles Megadrive, vues decoupees en sprites materiels (32x32 au plus, sans cases vides inutiles),
vues identiques a un retournement pres partagees. Sorties : src/sprites.bin (tuiles), src/sprites_d.c, gen/sprites.json (pour les mesures)."""
import os,sys,json,struct,numpy as np
from multiprocessing import Pool
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); sys.path.insert(0,os.path.join(R,'..','extraction'))
import images
W=np.array([.55,.8,.4]); PAL=np.array(images.palette('COTSUJIN.RGB'),float)
def dist(a,b): return (((a[:,None].astype(float)-b[None])*W)**2).sum(2)
def demi(im):
    """640 -> 320 : moyenne des deux points opaques ; un point sur deux suffit a garder le trait"""
    al=im!=255; w=al[...,0::2].astype(float)+al[...,1::2]; c=PAL[np.where(al,im,0)]*al[...,None]
    return np.clip(np.round((c[...,0::2,:]+c[...,1::2,:])/np.maximum(w,1)[...,None]*7/255),0,7).astype(int),w>=1
def paire(k,Q,O):
    """deux segments de laser bleu voisins (16x16, ecartes de vit/8 points le long de leur axe) en une image de 32x32, 16 vues"""
    q,a=Q[O.index('co2l.00%d'%k)]; ec=(0x60,0x68,0x74)[k]/8; C=np.zeros((16,32,32,3),int); M=np.zeros((16,32,32),bool)
    for v in range(16):
        t=v*np.pi/16; dx,dy=np.sin(t)*ec,-np.cos(t)*ec
        for f in (-.5,.5):
            x,y=int(np.floor(8+dx*f+.5)),int(np.floor(8+dy*f+.5)); z=a[v]; C[v,y:y+16,x:x+16][z]=q[v][z]; M[v,y:y+16,x:x+16]|=z
    return C,M
def rayon(k,Q,O):
    """double laser du boss 3 (laser.002, segments de 16x16 espaces de 0 a 12 points) : plusieurs segments en une image de 32x32 au plus, premier et dernier ecartes de 2k points sur le plus grand axe, 16 vues"""
    q,a=Q[O.index('laser.002')]; C=np.zeros((16,32,32,3),int); M=np.zeros((16,32,32),bool)
    for v in range(16):
        t=v*np.pi/16; s,c=np.sin(t),-np.cos(t); m=2*k/max(abs(s),abs(c)); n=2 if m<=12.6 else 3
        for f in np.linspace(-.5,.5,n):
            x,y=int(np.floor(8+s*m*f+.5)),int(np.floor(8+c*m*f+.5)); z=a[v]; C[v,y:y+16,x:x+16][z]=q[v][z]; M[v,y:y+16,x:x+16]|=z
    return C,M
def entier(ix):
    """une seule piece, le plus petit rectangle"""
    ys,xs=np.where(ix); y0,x0=int(ys.min()),int(xs.min()); k,l=-(-(int(ys.max())+1-y0)//8),-(-(int(xs.max())+1-x0)//8); assert k<=4 and l<=4
    p=np.zeros((k*8,l*8),np.uint8); b=ix[y0:y0+k*8,x0:x0+l*8]; p[:b.shape[0],:b.shape[1]]=b; return [(x0,y0,l,k,p.reshape(k,8,l,8).transpose(2,0,1,3).reshape(-1,8,8))]
def palette(U,N,k=15):
    c=[U[np.argmax(N)]]
    for _ in range(k-1): c.append(U[np.argmax(dist(U,np.array(c)).min(1)*N**.5)])
    c=np.array(c,float)
    for _ in range(30):
        a=dist(U,c).argmin(1); c=np.array([(U[a==i]*N[a==i,None]).sum(0)/N[a==i].sum() if (a==i).any() else c[i] for i in range(k)])
    return np.unique(np.round(c),axis=0).astype(int)
def couvre(g):
    """recouvre les cases pleines par des rectangles 4x4 au plus : (cases, rects)"""
    g=g.copy(); L=[]; H,V=g.shape
    while g.any():
        y,x=np.argwhere(g)[0]; m=None
        for x0 in range(max(0,x-3),x+1):
            for h in range(1,5):
                for l in range(x-x0+1,5):
                    b=g[y:y+h,x0:x0+l]
                    if b.shape!=(h,l): continue
                    if not(b[-1].any() and b[:,-1].any() and b[:,0].any()): continue
                    n=int(b.sum()); s=n-0.35*(h*l-n)
                    if m is None or s>m[0]: m=(s,x0,l,h)
        _,x0,l,h=m; L.append((x0,y,l,h)); g[y:y+h,x0:x0+l]=False
    return L
def decoupe(ix):
    """vue (H,W) d'index 0..15 -> liste (dx,dy,l,h) en points et tuiles"""
    if not ix.any(): return []
    ys,xs=np.where(ix); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; a=ix[y0:y1,x0:x1]; h,w=a.shape; E=[]
    for oy in range(8):
        for ox in range(8):
            H=-(-(h+oy)//8); V=-(-(w+ox)//8); p=np.zeros((H*8,V*8),np.uint8); p[oy:oy+h,ox:ox+w]=a; g=p.reshape(H,8,V,8).any((1,3)); E.append((g.sum()+3*(-(-H//4)*-(-V//4)),oy,ox,p,g))
    E.sort(key=lambda e:e[0]); m=None
    for c,oy,ox,p,g in E[:10]:
        L=couvre(g); s=5*len(L)+sum(l*k for _,_,l,k in L)
        if m is None or s<m[0]: m=(s,oy,ox,p,L)
    _,oy,ox,p,L=m; r=[]
    for x,y,l,k in L: t=p[y*8:(y+k)*8,x*8:(x+l)*8]; r.append((int(x0-ox+x*8),int(y0-oy+y*8),l,k,t.reshape(k,8,l,8).transpose(2,0,1,3).reshape(-1,8,8)))
    return r
if __name__=='__main__':
    O=json.load(open(os.path.join(R,'gen','ordre.json'))); F={f.lower():f for f in os.listdir(images.G)}; Q=[demi(images.lire(F[n.lower()])[0]) for n in O if n.lower() in F]
    S=np.concatenate([q[a] for q,a in Q]); U,N=np.unique(S,axis=0,return_counts=True); P=palette(U.astype(float),N.astype(float)); print(len(U),'couleurs ->',len(P),'; ecart moyen',round(float((dist(U,P).min(1)*N).sum()/N.sum()),3)); Q+=[paire(k,Q,O) for k in range(3)]; NR=len(Q); Q+=[rayon(k,Q,O) for k in range(1,9)]
    V=[];base=[]                                    # vues de toutes les images
    for q,a in Q:
        base.append(len(V)); ENT=len(V) if len(base)==NR+1 else ENT if len(base)>NR else 1<<30; ix=np.where(a,dist(q.reshape(-1,3),P).argmin(1).reshape(a.shape)+1,0).astype(np.uint8); V+=list(ix)
    d={}; blocs=[]; vue=[]                          # vue -> (bloc, retournement)
    for v in V:
        for f,z in enumerate((v,v[:,::-1],v[::-1],v[::-1,::-1])):
            k=(z.shape,z.tobytes())
            if k in d: vue.append((d[k],f)); break
        else: d[(v.shape,v.tobytes())]=len(blocs); vue.append((len(blocs),0)); blocs.append(v)
    with Pool(12) as p: D=p.map(decoupe,blocs,8)
    for (b,f),i in zip(vue,range(len(V))):
        if i>=ENT: D[b]=entier(blocs[b])
    # corps de boss immobiles poses en cases du plan A (corps_prepare, jeu.c) : l'image recalee sur les cases (coin du dessin a (ox,oy) modulo 8), un bloc de tuiles de plus, une carte de 16x12 cases
    CO=[]
    for n,ox,oy in (('promessa.bdy',4,6),('promessa.bd1',4,6)):
        i=O.index(n); v=base[i]; ix=V[v]; h,l=ix.shape; g=np.zeros((96,128),np.uint8); assert oy+h<=96 and ox+l<=128; g[oy:oy+h,ox:ox+l]=ix; tu={}; TT=[]; M=[]
        for cy in range(12):
            for cx in range(16):
                t=g[cy*8:cy*8+8,cx*8:cx*8+8]
                if not t.any(): M.append(0xFFFF); continue
                for fl,z in enumerate((t,t[:,::-1],t[::-1],t[::-1,::-1])):
                    if z.tobytes() in tu: M.append(tu[z.tobytes()]|fl<<11); break
                else: tu[t.tobytes()]=len(TT); M.append(len(TT)); TT.append(t)
        P_=np.array(M).reshape(12,16)!=0xFFFF; CO.append((i,len(blocs),vue[v][0],int(P_.any(0).nonzero()[0].max())+1,int(P_.any(1).nonzero()[0].max())+1,ox,oy,M)); blocs.append(ix); D.append([(0,0,1,1,np.array(TT))]); print('corps',n,CO[-1][3:5],'cases',len(TT),'tuiles')
    open(os.path.join(R,'src','corps.h'),'w',newline='\n').write('/* genere par gen/sprites.py */\n#ifndef CORPS_H\n#define CORPS_H\n#include "jeu.h"\ntypedef struct { U16 num,bloc,sprite,l,h,ox,oy; U16 c[192]; } CORPS;   /* image, bloc cale sur les cases, bloc des sprites, taille en cases, decalage ; carte de 16x12 cases, FFFF vide */\n#define NCORPS %d\nextern const CORPS CORPS_T[NCORPS];\n#endif\n'%len(CO))
    open(os.path.join(R,'src','corps.c'),'w',newline='\n').write('/* genere par gen/sprites.py */\n#include "corps.h"\nconst CORPS CORPS_T[NCORPS]={'+',\n'.join('{%d,%d,%d,%d,%d,%d,%d,{%s}}'%(*c[:7],','.join(map(str,c[7]))) for c in CO)+'};\n')
    # pieces de decor qui descendent (volets du niveau 4, structure du niveau 3) posees en cases du plan A (vol_prepare, jeu.c) : un jeu de cases par decalage (x&7, y&7) utile, un bloc de tuiles par groupe
    def VAX(n):
        w,h_,a,b_=struct.unpack('<HHhh',open(os.path.join(images.G,F[n.lower()]),'rb').read(8)); l=w>>3; l+=l&1; return (l<<7)-32,(h_<<5)-32   # comme gen/jeu_donnees.py
    VI=[];VV=[];VC=[]
    for grp in ((('tekkotu.040',(0,),(0,4)),('tekkotu.041',(0,),(0,4)),('tekkotu.042',(0,),(0,4)),('tekkotu.044',(0,),(0,4)),('tekkotu.043',(0,6),(0,4))),(('corony.wak',(0,),(0,2,4,6)),)):
        tu={}; TT=[]; nb=len(blocs)
        for n,xs,ys in grp:
            i=O.index(n); ix=V[base[i]]; h,l=ix.shape; idx=[[0]*8 for _ in range(4)]
            for ox in xs:
                for oy in ys:
                    H=(oy+h+7)//8; W=(ox+l+7)//8; g=np.zeros((H*8,W*8),np.uint8); g[oy:oy+h,ox:ox+l]=ix; deb_=[]; c0=len(VC)
                    for cy in range(H):
                        deb_.append(len(VC)-c0)
                        for cx in range(W):
                            t=g[cy*8:cy*8+8,cx*8:cx*8+8]
                            if not t.any(): continue
                            for fl,z in enumerate((t,t[:,::-1],t[::-1],t[::-1,::-1])):
                                if z.tobytes() in tu: k=tu[z.tobytes()]|fl<<11; break
                            else: k=tu[t.tobytes()]=len(TT); TT.append(t)
                            VC.append(((cy<<6)+(cx<<1))<<16|k)
                    deb_.append(len(VC)-c0); assert H<=5; VV.append((c0,W,H,(deb_+[deb_[-1]]*6)[:6])); idx[ox>>1][oy]=len(VV)
            VI.append((i,nb,idx))
        blocs.append(np.zeros((8,8),np.uint8)); D.append([(0,0,1,1,np.array(TT))]); print('volets',[n for n,_,_ in grp],len(TT),'tuiles')
    RG=[(0,[0]*8)]; IM_=[]   # rangs : origine verticale, puis un jeu de cases par y&7 (octets depuis VOL_V)
    for a,b,q in VI:
        ax,ay=VAX(O[a]); o=[]
        for z in q:
            if any(z): o.append(18*len(RG)); RG.append((ay,[20*k for k in z]))
            else: o.append(0)
        IM_.append((b,ax,o))
    open(os.path.join(R,'src','volets.h'),'w',newline='\n').write('/* genere par gen/sprites.py */\n#ifndef VOLETS_H\n#define VOLETS_H\n#include "jeu.h"\ntypedef struct { const U32 *c; U16 l,h,deb[6]; } VOLV;   /* cases (rang<<6|colonne<<1, tuile), taille en cases, premiere case de chaque rang */\ntypedef struct { U16 bloc; S16 ax; U16 r[4]; } VOLI;   /* bloc, origine, rang de VOL_R (octets) selon x&6 */\ntypedef struct { S16 ay; U16 v[8]; } VOLR;   /* origine, jeu de cases (octets depuis VOL_V) selon y&7 */\nextern const VOLI VOL_I[]; extern const VOLR VOL_R[]; extern const U16 VOL_IDX[]; extern const VOLV VOL_V[]; extern const U32 VOL_C[];\n#endif\n')
    open(os.path.join(R,'src','volets.c'),'w',newline='\n').write('/* genere par gen/sprites.py */\n#include "volets.h"\nconst U32 VOL_C[]={'+','.join(map(hex,VC))+'};\nconst VOLV VOL_V[]={{0,0,0,{0}},'+','.join('{VOL_C+%d,%d,%d,{%s}}'%(a,b,c,','.join(map(str,d))) for a,b,c,d in VV)+'};\nconst VOLI VOL_I[]={{0},'+','.join('{%d,%d,{%s}}'%(a,b,','.join(map(str,c))) for a,b,c in IM_)+'};\nconst VOLR VOL_R[]={'+','.join('{%d,{%s}}'%(a,','.join(map(str,c))) for a,c in RG)+'};\nconst U16 VOL_IDX[]={'+','.join(str(next((12*(k+1) for k,z in enumerate(VI) if z[0]==i),0)) for i in range(len(O)))+'};\n')
    tuiles=[];deb=[];nt=[]
    for L in D: deb.append(len(tuiles)); [tuiles.extend(t) for *_,t in L]; nt.append(len(tuiles)-deb[-1])
    T=np.array(tuiles,np.uint32).reshape(-1,8); w=sum(T[:,i]<<(28-4*i) for i in range(8)); open(os.path.join(R,'src','sprites.bin'),'wb').write(w.astype('>u4').tobytes())
    C=['#include "sprites.h"']; pc=[]; pv=[]; info=[]
    for (b,f),v in zip(vue,V):
        H,Wd=v.shape; pv.append(len(pc)); L=[]; t=0
        for i,(x,y,l,h,_) in enumerate(D[b]):
            X=Wd-x-l*8 if f&1 else x; Y=H-y-h*8 if f&2 else y; L.append((X,Y,l,h)); pc.append(f'{{{Y+140},{t|f<<11},{X+128},{(l-1)<<2|(h-1)},0}}'); t+=l*h
        info.append((b,nt[b],L))
    C.append('const PIECE PIECES[]={'+',\n'.join(pc)+'};'); pv.append(len(pc))
    C.append('const VUE VUES[]={'+',\n'.join(f'{{&PIECES[{pv[i]}],{b*4},{len(D[b])}}}' for i,(b,f) in enumerate(vue))+'};')
    C.append('const BLOC BLOCS[]={'+',\n'.join(f'{{{deb[i]*32}UL,{nt[i]}}}' for i in range(len(blocs)))+'};')
    # fumee des missiles : posee en cases du plan A, a 4 points pres ; FUMEE[vue*4+(y&4)/2+(x&4)/4] = 4 fois (tuile, case), tuile FFFF : fini
    q,a=Q[O.index('co2h.001')]; tu={}; TT=[]; FU=[]
    for v in range(len(q)):
        ix=np.where(a[v],dist(q[v].reshape(-1,3),P).argmin(1).reshape(a[v].shape)+1,0).astype(np.uint8); assert ix.shape==(8,8)
        for sy in (0,4):
            for sx in (0,4):
                g=np.zeros((16,16),np.uint8); g[sy:sy+8,sx:sx+8]=ix; L=[]
                for cy in (0,1):
                    for cx in (0,1):
                        t=g[cy*8:cy*8+8,cx*8:cx*8+8]
                        if not t.any(): continue
                        for fl,z in enumerate((t,t[:,::-1],t[::-1],t[::-1,::-1])):
                            if z.tobytes() in tu: L.append((tu[z.tobytes()]|fl<<11,cy*64+cx*2)); break
                        else: tu[t.tobytes()]=len(TT); L.append((len(TT),cy*64+cx*2)); TT.append(t)
                FU.append(L+[(0xFFFF,0)]*(4-len(L)))
    T=np.array(TT,np.uint32).reshape(-1,8); open(os.path.join(R,'src','fumee.bin'),'wb').write(sum(T[:,i]<<(28-4*i) for i in range(8)).astype('>u4').tobytes()); print('fumee :',len(TT),'tuiles')
    C.append('const U16 FUMEE[%d][4][2]={'%len(FU)+','.join('{'+','.join('{%d,%d}'%c for c in l)+'}' for l in FU)+'};')
    pal=[0]+[int(b<<9|g<<5|r<<1) for r,g,b in P]+[0]*(15-len(P)); C.append('const U16 SPR_PAL[16]={'+','.join(map(str,pal))+'};')
    open(os.path.join(R,'src','sprites_d.c'),'w').write('\n'.join(C)+'\n')
    open(os.path.join(R,'src','sprites.h'),'w').write(f'''/* genere par gen/sprites.py */
#ifndef SPRITES_H
#define SPRITES_H
#include "jeu.h"
typedef struct {{ U32 pos; U16 n; }} BLOC;                 /* place dans sprites.bin, tuiles */
#define NBLOC {len(blocs)}
#define NVUE {len(vue)}
extern const PIECE PIECES[]; extern const VUE VUES[]; extern const BLOC BLOCS[]; extern const U16 SPR_PAL[16]; extern const U8 SPR_TUILES[],FUMEES[]; extern const U16 FUMEE[][4][2];
#define FUMEE_N {len(TT)}
#endif
''')
    json.dump(dict(ordre=O,base=base,info=info,tailles=[(int(v.shape[1]),int(v.shape[0])) for v in V]),open(os.path.join(R,'gen','sprites.json'),'w'))
    print(len(V),'vues,',len(blocs),'blocs,',len(tuiles),'tuiles =',len(tuiles)*32//1024,'Ko ; pieces par vue',round(len(pc)/len(V),2),'max',max(len(L) for L in D),'; bloc le plus gros',max(nt))
