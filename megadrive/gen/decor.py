"""decor.py : decors des 7 niveaux, panneau, etoiles -> src/decors.bin, src/cartes.bin, src/panneau.bin, src/etoiles.bin, src/donnees.c/.h
Largeur / 2 (640x200 -> 320x200), couleurs moyennees ; chaque motif du decor choisit la meilleure de 2 palettes de 15 couleurs (bit 13 de la carte)."""
import os,sys,numpy as np
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); sys.path.insert(0,os.path.join(R,'..','extraction'))
import decors,images
from mag import mag
rng=np.random.default_rng(1); PAL=np.array(images.palette('COTSUJIN.RGB'),float)
def md(c): return np.clip(np.round(np.asarray(c,float)*7/255),0,7).astype(int)
def moyenne(pts,poids,k):
    """k couleurs MD par k-moyennes ponderees"""
    k=min(k,len(pts)); c=[pts[np.argmax(poids)]]
    for _ in range(k-1):
        e=min_d(pts,np.array(c)).min(1)*poids**.5; c.append(pts[np.argmax(e)])
    c=np.array(c,float)
    for _ in range(20):
        a=min_d(pts,c).argmin(1)
        for i in range(k):
            s=a==i
            if s.any(): c[i]=(pts[s]*poids[s,None]).sum(0)/poids[s].sum()
    return np.unique(np.round(c),axis=0)
W=np.array([.55,.8,.4])
def min_d(a,b): return (((a[:,None]-b[None])*W)**2).sum(2)
FIXE=np.array([[7,7,7],[1,1,2],[0,0,0],[0,7,7],[7,0,7]],float)   # couleurs 11 a 15 de la palette 1, a tous les niveaux : blanc, ardoise et noir du panneau, cyan et magenta de ses textes
def avec_fixe(u,q):
    s=(min_d(u,FIXE)>0).all(1); p=moyenne(u[s],q[s],10) if s.any() else FIXE[:1]; return np.vstack([p,np.repeat(p[:1],10-len(p),0),FIXE])
def palettes(t,n,k=15,fixe=False):
    """t : tuiles (N,64,3) en 0..7 ; n palettes ; renvoie palettes et choix"""
    ch=np.argsort(np.argsort((t*[1,0,-1]).sum((1,2))))*n//len(t)
    for _ in range(12):
        P=[]
        for i in range(n):
            s=t[ch==i].reshape(-1,3)
            if not len(s): s=t.reshape(-1,3)
            u,q=np.unique(s,axis=0,return_counts=True); P.append(avec_fixe(u.astype(float),q.astype(float)) if fixe and i==n-1 else moyenne(u.astype(float),q.astype(float),k))
        e=np.stack([min_d(t.reshape(-1,3),p).min(1).reshape(len(t),64).sum(1) for p in P],1); c2=e.argmin(1)
        if (c2==ch).all(): break
        ch=c2
    return P,ch,e.min(1).sum()/t.size
def indices(t,p): return min_d(t.reshape(-1,3).astype(float),p).argmin(1).reshape(-1,8,8)+1
def tuiles_uniques(ix):
    """index (N,8,8) -> tuiles sans doublon et attributs de retournement"""
    d={};U=[];A=[]
    for t in ix:
        for f,v in enumerate((t,t[:,::-1],t[::-1],t[::-1,::-1])):
            b=v.tobytes()
            if b in d: A.append(d[b]|f<<11); break
        else: d[t.tobytes()]=len(U); A.append(len(U)); U.append(t)
    return np.array(U),np.array(A)
def mots(U): U=U.astype(np.uint32).reshape(-1,8); return sum(U[:,i]<<(28-4*i) for i in range(8))
def vdp(p): p=np.vstack([[0,0,0],p]).astype(int); p=np.vstack([p,np.zeros((16-len(p),3),int)]); return [int(b<<9|g<<5|r<<1) for r,g,b in p]

def demi(rgb): return (rgb[...,0::2,:]+rgb[...,1::2,:])/2
def ecrit_bin(nom,v): open(os.path.join(R,'src',nom),'wb').write(v)
def niv(n):
    ch,m=decors.niveau(n); brut=open(os.path.join(images.J,f'MAP_DATA.00{n}'),'rb').read().ljust(65536,b'\0')[:65536]; m=np.frombuffer(brut,'<u2').copy()&0x13FF
    u=np.unique(m&1023); nb=int(u.max())+1; t=md(demi(PAL[ch[:nb]])).reshape(-1,64,3); P,choix,err=palettes(t[u],2,fixe=True)
    c=np.zeros(nb,int); c[u]=choix; ix=np.where(c[:,None,None]==0,indices(t,P[0]),indices(t,P[1])); m|=(c[m&1023]<<13).astype(np.uint16)
    return mots(ix).astype('>u4').tobytes(),m.astype('>u2').tobytes(),vdp(P[0])+vdp(P[1]),nb,round(float(err),4)
def titre():
    """TITLE0B.MAG (GRAPHIC 1, choix par defaut), 28 colonnes de gauche ; 640x400 -> 320x200 : moyenne de 2x2 points ; le panneau de droite est celui du jeu"""
    a,_=mag(os.path.join(images.J,'TITLE0B.MAG')); c=np.array(images.palette('TITLE.RGB'),float)[a[:,:448]]; c=(c[::2]+c[1::2])/2; t=md(demi(c)).reshape(25,8,28,8,3).transpose(0,2,1,3,4).reshape(-1,64,3)
    P,choix,err=palettes(t,2,fixe=True); ix=np.where(choix[:,None,None]==0,indices(t,P[0]),indices(t,P[1])); U,A=tuiles_uniques(ix); return U,A|choix<<13,vdp(P[0])+vdp(P[1]),err,P,ix,choix
def omedeto():
    """OMEDETO.MAG, fond du classement (3D9A), aux couleurs de TITLE.RGB ; une palette ; a droite l'original est noir"""
    a,_=mag(os.path.join(images.J,'OMEDETO.MAG')); c=np.array(images.palette('TITLE.RGB'),float)[a[:,:448]]; c=(c[::2]+c[1::2])/2; t=md(demi(c)).reshape(25,8,28,8,3).transpose(0,2,1,3,4).reshape(-1,64,3)
    P,_,err=palettes(t,1); U,A=tuiles_uniques(indices(t,P[0])); return U,A,vdp(P[0]),err
def ideogrammes():
    """TI0 et TI1.MAG (ouverture) : 640x400 -> 320x200 en gardant les numeros de couleur, car ce sont les palettes A00 a A15.RGB qui les animent :
    chaque point prend, dans les 2x2, la couleur la plus proche de leur moyenne sur l'ensemble des 16 palettes. Numeros 0-7, 14, 15 -> 1-10 (rien de transparent)"""
    P=np.array([images.palette('A%02d.RGB'%i) for i in range(16)],float); V=[*range(8),14,15]; C=P[:,V].transpose(1,0,2).reshape(10,-1); no=np.zeros(16,int); no[V]=range(10); R=[]
    for n in ('TI0.MAG','TI1.MAG'):
        a,_=mag(os.path.join(images.J,n)); a=no[a[:,:448]]; q=C[a]; m=(q[::2,::2]+q[1::2,::2]+q[::2,1::2]+q[1::2,1::2])/4; ix=np.stack([((m-c)**2).sum(2) for c in C],2).argmin(2)+1
        R.append(tuiles_uniques(ix.astype(np.uint8).reshape(25,8,28,8).transpose(0,2,1,3).reshape(-1,8,8)))
    return R,[[0]+[int(b<<9|g<<5|r<<1) for r,g,b in md(p[V])]+[0]*5 for p in P]
def fond_titre(P,U):
    """TI2.MAG : l'image du titre sans ses textes, aux deux palettes du titre ; seules les tuiles que le titre n'a pas sont ajoutees"""
    a,_=mag(os.path.join(images.J,'TI2.MAG')); c=np.array(images.palette('TITLE.RGB'),float)[a[:,:448]]; c=(c[::2]+c[1::2])/2; t=md(demi(c)).reshape(25,8,28,8,3).transpose(0,2,1,3,4).reshape(-1,64,3)
    ch=np.stack([min_d(t.reshape(-1,3).astype(float),p).min(1).reshape(-1,64).sum(1) for p in P],1).argmin(1); ix=np.where(ch[:,None,None]==0,indices(t,P[0]),indices(t,P[1])); T,A=tuiles_uniques(np.concatenate([U,ix])); assert (T[:len(U)]==U).all()
    return T[len(U):],A[len(U):]|ch<<13
if __name__=='__main__':
    from multiprocessing import Pool
    import re
    with Pool(7) as p: N=p.map(niv,range(8))
    T=b''; C=['#include "donnees.h"','const NIVEAU NIVEAUX[8]={']
    t,m,pal,nb,err=N.pop(0); T0=t; M0=m[:4096]; C.append(f'{{DECORS+{sum(len(x[0]) for x in N)},(const U16*)(CARTES+{7*65592}),{{{",".join(map(str,pal))}}}}}'); print('ouverture :',nb,'tuiles, ecart moyen',err)   # la scene de l'ouverture n'avance que de 160 points : 2048 cases suffisent
    for n,(t,m,pal,nb,err) in enumerate(N,1): print('decor',n,':',nb,'tuiles, ecart moyen',err); C.append(f',{{DECORS+{len(T)},(const U16*)(CARTES+{(n-1)*65592}),{{{",".join(map(str,pal))}}}}}'); T+=t
    C.append('};'); ecrit_bin('decors.bin',T+T0); ecrit_bin('cartes.bin',b''.join(m+m[:56] for _,m,*_ in N)+M0)
    # palettes 2 (sprites) et 3 (sprites touches : eclaircis) ; le panneau choisit la meilleure des deux pour chaque tuile
    v=[int(x) for x in re.search(r'SPR_PAL\[16\]=\{([^}]*)',open(os.path.join(R,'src','sprites_d.c')).read()).group(1).split(',')]; P2=np.array([(x>>1&7,x>>5&7,x>>9&7) for x in v[1:]],float); P3=np.round(P2+(7-P2)*.65)
    im,i=images.lire('WAKU.0'); a=im[0]; rgb=PAL[np.where(a==255,0,a)]; h=min(200,i['h']); lar=min(192,i['w']); f=np.zeros((208,192,3)); f[4:h+4,:lar]=rgb[:h,:lar]   # l'image commence a la ligne 12 : le cadre est decale de 4 lignes dans les cases de la fenetre
    noir=int(P2.sum(1).argmin())+1
    # textes du panneau : une tuile a soi par case variable (ordre de panneau(), jeu.c), composee en jeu : fond du cadre + caractere. Couleurs : attributs du texte PC-98
    police=open(os.path.join(R,'..','extraction','police.bin'),'rb').read(); fonds=md(demi(f)).reshape(26,8,12,8,3).transpose(0,2,1,3,4)
    def glyphe(c):
        if c==91: b=np.zeros((8,8),bool); b[5,[1,3,5]]=True; return b
        if 96<=c<100:   # les deux ideogrammes de MANIA (police du PC-98, 16x16), sur deux cases chacun : en une seule, comme dans l'original, ils seraient illisibles
            k=((0x45,0x6C),(0x4A,0x7D))[(c-96)>>1]; o=0x1800+((k[0]-0x21)*96+k[1]-0x20)*32; q=open(os.path.join(R,'..','outils','np2kai','FONT.ROM'),'rb').read()[o:o+32]
            return np.array([[q[y+16*(c&1)]>>7-x&1 for x in range(8)] for y in range(16)]).reshape(8,2,8).max(1)>0
        q=police[(c-32)*32:(c-31)*32]; b=np.array([[(q[y+16*(x>>3)]>>(7-(x&7)))&1 for x in range(16)] for y in range(16)]); return b.reshape(8,2,8,2).sum((1,3))>=2
    P1=np.vstack([np.full((10,3),99.),FIXE]); proche=lambda c:int(min_d(np.array([c],float),P2).argmin())+1
    ROUGE,JAUNE,BLANC,CYAN,MAGENTA,BLEU=(2,proche([7,0,0])),(2,proche([7,7,0])),(2,proche([7,7,7])),(1,14),(1,15),(2,proche([1,1,7])); rouge=ROUGE[1]
    def fond(x,y,pal): return min_d(fonds[y,x-28].reshape(-1,3).astype(float),P1 if pal==1 else P2).argmin(1).reshape(8,8)+1
    CA=[(36-i,7,ROUGE) for i in range(8)]+[(36-i,10,CYAN) for i in range(8)]+[(29+i,13,(ROUGE,JAUNE,BLANC)[(i>4)+(i>7)]) for i in range(10)]+[(34+i,21,BLANC) for i in range(5)]+[(38,22,CYAN),(37,22,CYAN),(34,17,MAGENTA),(35,17,MAGENTA),(37,24,BLANC)]
    # chaque caractere est a cheval sur deux tuiles (4 lignes dans chacune). Caracteres 29 et 30 (bombes) et 32 et 31 (vies), l'un sous l'autre : une tuile en commun, en palette 1
    VOISIN={29:32,30:31}; assert all((CA[a][0],CA[a][1]+1)==CA[b][:2] for a,b in VOISIN.items()); FX=[(37,7,'0',ROUGE),(37,10,'0',CYAN)]+[(30+i,24,c,BLANC) for i,c in enumerate('CREDIT')]   # textes qui ne changent pas
    PLACES=[(q,q+1) for q in list(range(0x6E2,0x700,2))+list(range(0x741,0x747,2))]; assert len(PLACES)==18   # trous de la memoire video, apres les etoiles et le defilement ; les autres apres le cadre
    # habillages (option SIDE) : 0 TEXT, 1 GRAPHIC 1 (WAKU.0), 2 GRAPHIC 2 (WAKU.1) en jeu ; 3 et 4 : les memes au titre (droite de TITLE0B et TITLE0C) ; TEXT est le meme partout
    # numeros de tuiles : 2 a 35 les textes (memes places pour tous), 36 a 249 le cadre, la suite dans 7 places libres (HAB_DST)
    HAB_CADRE,HAB_PLUS=214,list(range(0x74C,0x753)); vd=HAB_PLUS; TU=[]; suite=2
    for i in range(len(CA)):
        if i<18: a=PLACES[i][0]
        elif i in VOISIN.values(): a=TU[[q for q,v in VOISIN.items() if v==i][0]]+1
        elif i in VOISIN: a=suite; suite+=3
        else: a=suite; suite+=2
        TU.append(a)
    base=suite; NPAN=base-2+HAB_CADRE; CO=[(co*0x11111111,(11 if i in VOISIN else co)*0x11111111) for i,(_,_,(p,co)) in enumerate(CA)]
    p2=open(os.path.join(R,'..','extraction','police2.bin'),'rb').read()
    def cadre_texte():
        """A985, SIDE TEXT : cadres et mots en caracteres du jeu, 16x16 reduits a 8x8 ; image de 96x208 deja a l'echelle, ligne 0 = 4 lignes au-dessus de l'image"""
        F=np.zeros((208,96,3)); CL={0x61:(255,0,255),0xA1:(0,255,255),0xE1:(255,255,255),0x41:(255,0,0)}
        def pose(bx,t,at):
            for n,c in enumerate(t):
                if c==32: continue
                q=(p2 if c>=0x80 else police)[(c-(0x80 if c>=0x80 else 32))*32:][:32]; b=np.array([[(q[y+16*(x>>3)]>>(7-(x&7)))&1 for x in range(16)] for y in range(16)]).reshape(8,2,8,2).sum((1,3))>=2
                x=(bx%160//4+n-28)*8; y=bx//160*8+4; F[y:y+8,x:x+8][b]=CL[at]
        H=lambda h:bytes.fromhex(h)
        pose(0x110,H('606162636420656266666467'),0x61); pose(0x1B0,H('707172737420757276767477'),0xA1)
        haut,bas=H('808182838485868788898a8b'),H('909192939495969799999a9b')
        pose(0x7F0,haut,0xE1); pose(0x930,bas,0xE1); pose(0x890,b'n',0xE1); pose(0x8BC,b'o',0xE1); pose(0xA70,H('80818283848586878b'),0xE1); pose(0xBB0,H('90919293949596979b'),0xE1); pose(0xB10,b'n',0xE1); pose(0xB30,b'o',0xE1)
        pose(0xCF0,haut,0xE1); pose(0xED0,bas,0xE1); pose(0xD90,b'n',0xE1); pose(0xE30,b'n',0xE1); pose(0xDBC,b'o',0xE1); pose(0xE5C,b'o',0xE1)
        pose(0x434,b'HI-SCORE',0x41); pose(0x620,b'SCORE',0xA1); pose(0xB14,b'AREA-0',0x61); pose(0xD94,b'BOMB',0x41); pose(0xE34,b'LEFT',0xA1); return F
    def grille(f,c):   # les traits verticaux d'un point de la grille gardent leur couleur au lieu d'etre fondus dans le noir
        g=demi(f); a,b=f[:,0::2],f[:,1::2]; e=lambda q,v:(q==np.array(v,float)).all(2); g[(e(a,c)&e(b,(0,0,0)))|(e(b,c)&e(a,(0,0,0)))]=c; return g
    L45=dict(H='99F99',I='88888',G='F8B9F',S='F8F1F',C='F888F',O='F999F',R='F9FA9',E='F8E8F')
    def mots_nets(f,violet=False):
        """HIGH SCORE et SCORE : traits d'un point sur la grille du PC-98, a moitie perdus dans la reduction ; reecrits en lettres de 4x5 points Megadrive (sans le tiret, demande de l'utilisateur)"""
        if violet:   # GRAPHIC 2 : 3x7 points, entre les traits de la grille, qui restent
            L37=dict(H='5557555',I='2222222',G='7444557',S='7447117',C='7444447',O='7555557',R='7557655',E='7447447')
            for y,x1,t in((68,104,zip('HIGHSCORE',(12,16,20,24,32,36,40,44,48))),(92,64,zip('SCORE',(12,16,20,24,28)))):
                z=f[y:y+7,24:x1]; blanc=z.reshape(-1,3)[z.reshape(-1,3).sum(1).argmax()].copy(); z[z.sum(2)>300]=0
                for c,x in t:
                    for r in range(7):
                        for b in range(3):
                            if int(L37[c][r])>>(2-b)&1: f[y+r,2*(x+b):2*(x+b)+2]=blanc
            return
        for y,x0,x1,t in((69,88,178,zip('HIGHSCORE',(44,49,51,56,65,70,75,80,85))),(78,5,52,zip('SCORE',(3,8,13,18,23)))):
            z=f[y:y+5,x0:x1].reshape(-1,3); q,k=np.unique(z,axis=0,return_counts=True); blanc=q[q.sum(1).argmax()]; k[q.sum(1).argmax()]=0; f[y:y+5,x0:x1]=q[k.argmax()]
            for c,x in t:
                for r in range(5):
                    for b in range(4):
                        if int(L45[c][r],16)>>(3-b)&1: f[y+r,2*(x+b):2*(x+b)+2]=blanc
    def waku(n):
        im,i=images.lire(n); a=im[0]; rgb=PAL[np.where(a==255,0,a)]; h=min(200,i['h']); lar=min(192,i['w']); f=np.zeros((208,192,3)); f[4:h+4,:lar]=rgb[:h,:lar]; mots_nets(f,n=='WAKU.1'); return grille(f,(85,34,153))   # l'image commence a la ligne 12 : le cadre est decale de 4 lignes
    def droite(n): a,_=mag(os.path.join(images.J,n)); c=np.array(images.palette('TITLE.RGB'),float)[a[:,448:640]]; f=np.zeros((208,192,3)); f[4:204]=(c[::2]+c[1::2])/2; mots_nets(f,n=='TITLE0C.MAG'); return grille(f,(0,0,102))
    PT=md(np.array(images.palette('TITLE.RGB'),float)[1:]).astype(float); PT=np.vstack([PT[:13],PT[13:],[[0,0,0]]])[:15]; PT[5]=0   # palette 3 au titre : TITLE.RGB (noir a la place de 333388, presque inutilise)
    def habit(nom,f,titre=False,fixes=(),choix=((2,P2),(3,P3))):
        """cartes : 0 tout, 1 CREDIT eteint, 2 (titre) sans aucun texte ; fixes : cases de texte jamais ecrites, le dessin du fond y reste entier"""
        global fonds
        fonds=md(f).reshape(26,8,12,8,3).transpose(0,2,1,3,4); tp=fonds.reshape(-1,64,3); e=np.stack([min_d(tp.reshape(-1,3).astype(float),p).min(1).reshape(-1,64).sum(1) for _,p in choix],1); c=e.argmin(1)
        nu=np.stack([indices(tp,p) for _,p in choix])[c,np.arange(312)]; npal=np.array([k for k,_ in choix])[c]; ix=nu.copy(); pal=npal.copy(); mots_=set(); CRn=[y*12+x-28 for y in(24,25) for x in range(30,38)]
        for x,y,k,(p,co) in FX:
            g=glyphe(ord(k))
            for d in(0,1): n=(y+d)*12+x-28; ix[n]=fond(x,y+d,p); pal[n]=p; z=ix[n][4:] if d==0 else ix[n][:4]; z[g[:4] if d==0 else g[4:]]=co; mots_.add(n)
        cases={}; FO=[]
        for i,(x,y,(p,co)) in enumerate(CA):
            pb=1 if i in VOISIN else p; FO+=[fond(x,y,p),fond(x,y+1,pb)]
            if i in fixes: continue
            for d,pp in((0,p),(1,pb)): n=(y+d)*12+x-28; cases[n]=TU[i]+d|pp<<13|0x8000; mots_.add(n)
        for n in cases: ix[n]=noir; pal[n]=2
        ens=sorted(mots_|set(CRn)) if titre else CRn; U,A=tuiles_uniques(np.concatenate([ix,nu[ens]])); n0=len(U); err=0
        while len(U)>HAB_CADRE+7:   # trop de tuiles : fondre les deux plus proches
            V=choix[-1][1][U.reshape(len(U),-1)-1].reshape(len(U),-1); D=((V[:,None]-V[None])**2).sum(2)+np.eye(len(U))*1e9; a,b=np.unravel_index(D.argmin(),D.shape); a,b=min(a,b),max(a,b); err+=D[a,b]
            t=A&0x7FF; A=np.where(t==b,a|A&0x1800,np.where(t>b,A-1,A)); U=np.delete(U,b,0)
        num=lambda v:(base+(v&0x7FF) if (v&0x7FF)<HAB_CADRE else HAB_PLUS[(v&0x7FF)-HAB_CADRE])|v&0x1800
        c0=[cases.get(n,num(int(A[n]))|int(pal[n])<<13|0x8000) for n in range(312)]; sans={n:num(int(A[312+k]))|int(npal[n])<<13|0x8000 for k,n in enumerate(ens)}
        c1=[sans[n] if n in CRn else v for n,v in enumerate(c0)]; c2=[sans.get(n,v) for n,v in enumerate(c0)] if titre else c1
        print('panneau',nom,':',n0,'tuiles',f'(ramenees a {len(U)}, ecart {err:.0f})' if n0>len(U) else '',', ecart',round(float(e.min(1).sum()/tp.size),4)); U=np.concatenate([U,np.full((HAB_CADRE+7-len(U),8,8),noir)])
        return mots(U).astype('>u4').tobytes()+np.array([c0,c1,c2],'>u2').tobytes()+mots(np.array(FO)).astype('>u4').tobytes()
    b=habit('TEXT',cadre_texte(),True,(),((2,P2),(1,P1)))+habit('GRAPHIC 1',waku('WAKU.0'))+habit('GRAPHIC 2',waku('WAKU.1'))+habit('titre 1',droite('TITLE0B.MAG'),True,range(16,35),((3,PT),))+habit('titre 2',droite('TITLE0C.MAG'),True,(),((3,PT),)); assert len(b)==5*11248,len(b); ecrit_bin('panneau.bin',b)
    C.append('const U16 HAB_DST[7]={'+','.join(map(str,HAB_PLUS))+'};'); C.append('const U16 HAB_PAL[16]={'+','.join(map(str,vdp(PT)))+'};'); C.append('const U16 PAL_TOUCHE[16]={0,'+','.join(str(int(b)<<9|int(g)<<5|int(r)<<1) for r,g,b in P3)+'};')
    MINUS={'e':'......../......../.#####../##...##./#######./##....../.#####../........','g':'......../......../.######./##...##./##...##./.######./.....##./.#####..','a':'......../......../.#####../.....##./.######./##...##./.######./........',
           'd':'.....##./.....##./.######./##...##./##...##./##...##./.######./........','r':'......../......../##.###../###..##./##....../##....../##....../........','i':'...##.../......../..###.../...##.../...##.../...##.../..####../........',
           'v':'......../......../##...##./##...##./.##.##../..###.../...#..../........','o':'......../......../.#####../##...##./##...##./##...##./.#####../........','t':'..##..../..##..../######../..##..../..##..../..##.##./...###../........',
           'l':'..###.../...##.../...##.../...##.../...##.../...##.../..####../........',':':'......../...##.../...##.../......../...##.../...##.../......../........'}   # la police du jeu n'a ni minuscules ni deux-points : dessines pour le nom de l'auteur du portage
    dessin=lambda t:np.array([[x=='#' for x in l] for l in t.split('/')]); assert all(dessin(t).shape==(8,8) for t in MINUS.values())
    ecrit_bin('pan_police.bin',mots(np.array([glyphe(c)*15 for c in range(32,128)]+[dessin(t)*15 for t in MINUS.values()])).astype('>u4').tobytes())
    C.append('const PTEXTE PAN_CASES[PAN_N]={'+','.join('{0x%08X,0x%08X,%d}'%(*c,a<<5) for c,a in zip(CO,TU))+'};')
    # textes du bilan (aire de jeu, plan A) : 4 couleurs ; tuiles posees dans les trous de la memoire video : colonnes invisibles de la fenetre (sauf la rangee 1, noire, qui couvre la ligne 11), fin de la fenetre, apres E820
    TROUS=[0x780+4*y for y in range(2,26)]+[0x783+4*y for y in range(28)]+list(range(0x7F0,0x800))+list(range(0x747,0x74B))+list(range(0x753,0x760))+list(range(0x774,0x780))+[0x780+4*y+k for y in(26,27) for k in(0,1,2) if y==27 or k==0]+list(range(0x74B,0x753))   # et apres la table des sprites ; rangees 26 (sauf le panneau) et 27 de la fenetre, jamais affichees
    bilan_t='CO2 CHIP POINT JUNK BOMBER TOTAL 0123456789 -*'; boss='DECALOGUE PROMESSA APOCALYPSE ARK POMP HOLY'
    def scripts(attr):   # textes ecrits par l'instruction AC des scripts du niveau 6 (position, attribut, adresse)
        import re,struct
        b=open(os.path.join(images.J,'ENEMYDAT.006'),'rb').read()[2:]; r=''
        for z in range(len(b)-6):
            if b[z]!=0xAC or b[z+3]!=attr: continue
            q=struct.unpack('<H',b[z+4:z+6])[0]; t=b[q:b.find(b'\0',q)]
            if struct.unpack('<H',b[z+1:z+3])[0]<4000 and len(t)>5 and re.fullmatch(rb'(?:[ -~]|\x81c)+',t): r+=t.replace(b'\x81c',b'[').decode()   # [ : points de suspension
        return r
    MANIA_T="LET'S PLAY `abcMANIA!!"; RANK_T="LET'S TRY NORMAL RANK!"   # 5913, BBAE ; ` a b c : les ideogrammes
    JEUX=[[(BLANC,bilan_t),(ROUGE,'NO MISS*2'+boss),(CYAN,'CONTINUE/10'),(JAUNE,'NO BOMBER*2 MISS 0123456789 - STAGE BOSS X')],
          [(BLANC,bilan_t+scripts(0xE1)),(ROUGE,'NO MISS*2'+scripts(0x41)+MANIA_T),(CYAN,'CONTINUE/10'+scripts(0xA1)),(JAUNE,'NO BOMBER*2 LEFT CREDIT 0123456789'+scripts(0xC1))],
          [(BLANC,'CONTINUE RETRY ?0123456789'),(BLEU,'YES NO'),(CYAN,'YES NO'),(JAUNE,'')],
          [(BLANC,'PLEASE ENTRY YOUR NAME'),(ROUGE,''),(CYAN,'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789?!/-.'),(JAUNE,'ENDL')],
          [(BLANC,''),(MAGENTA,'CO2-PRO- PRESENTS 1996 FLAME ZAPPER'),(BLANC,''),(CYAN,'CODE NAME')],
          [(BLANC,RANK_T),(BLANC,''),(BLANC,''),(BLANC,'')]]   # 4 : ouverture ; 2 : CONTINUE ? et RETRY ?, partie figee ; 3 : saisie du nom
    SPR_FIN=1536-int(re.search(r'FUMEE_N (\d+)',open(os.path.join(R,'src','sprites.h')).read())[1]); TT_=np.zeros((6,4,68),int); GG=[]; TROUS0=TROUS   # niveau 6 : 16 tuiles prises a la fin de celles des sprites
    for u,LET in enumerate(JEUX):
        TROUS=TROUS0[:-7]+([SPR_FIN-16+i for i in range(16)] if u==1 else [])   # les 7 dernieres : CREDIT eteint
        GL=[(k,c) for k,(_,t) in enumerate(LET) for c in dict.fromkeys(t.replace(' ',''))]; L_=[]; vus={}
        for k,c in GL:   # un caractere qui est le retourne d'un autre de meme couleur (6 et 9...) prend la meme tuile
            g=glyphe(ord(c)); r=next(((vus[q],f) for f,q in((0x800,(k,g[:,::-1].tobytes())),(0x1000,(k,g[::-1].tobytes())),(0x1800,(k,g[::-1,::-1].tobytes()))) if q in vus),None)
            if r: n,f=r
            else: assert len(L_)<len(TROUS),(u,k,c); n,f=TROUS[len(L_)],0; vus[k,g.tobytes()]=n; L_.append('{%d,%d,0x%08X}'%(n<<5,ord(c)-32,LET[k][0][1]*0x11111111))
            TT_[u,k,ord(c)-32]=0x8000|LET[k][0][0]<<13|f|n
        print('textes, jeu',u,':',len(GL),'caracteres,',len(L_),'tuiles sur',len(TROUS)); assert len(set(TT_[u][TT_[u]>0]))==len(GL)
        if u==4:   # ouverture : l'auteur du portage, couleur 30 (blanc puis fondu, main.c)
            PORT='Megadrive Port : MADevil'; v={}
            for c in dict.fromkeys(PORT.replace(' ','')): v[c]=TROUS[len(L_)]; L_.append('{%d,%d,0x%08X}'%(v[c]<<5,96+list(MINUS).index(c) if c in MINUS else ord(c)-32,CYAN[1]*0x11111111))
            C.append('const U16 PORTAGE[%d]={'%len(PORT)+','.join(str(0x8000|CYAN[0]<<13|v[c]) if c in v else '0' for c in PORT)+'};'); PORT_N=len(PORT)
        GG.append(L_)
        if u==3: RANG_T=TROUS[len(L_):len(L_)+5]; assert len(RANG_T)==5   # le rang de la saisie est a cheval sur les cases : 5 tuiles composees en jeu
    TXT_N=max(map(len,GG)); GG=[l+['{0,0,0}']*(TXT_N-len(l)) for l in GG]
    C.append('const U16 TXT_TUILES[6][4][68]={'+','.join('{'+','.join('{'+','.join(map(str,l))+'}' for l in u)+'}' for u in TT_)+'};')
    C.append('const TXTG TXT_G[6][TXT_N]={'+','.join('{'+','.join(l)+'}' for l in GG)+'};')
    C.append('const PCASE TXT_COUL[4]={'+','.join('{0,0,%d,0x%08X}'%(p,c*0x11111111) for p,c in (BLANC,BLEU,CYAN,JAUNE))+'};')
    C.append('const U16 TXT_RANG[5]={'+','.join(map(str,RANG_T))+'};')
    Uo,Ao,Po,eo=omedeto(); ecrit_bin('omedeto.bin',mots(Uo).astype('>u4').tobytes()); print('omedeto :',len(Uo),'tuiles, ecart',round(float(eo),4)); C.append('const U16 OMEDETO_CARTE[700]={'+','.join(str(int(x)) for x in Ao)+'};'); C.append('const U16 OMEDETO_PAL[16]={'+','.join(map(str,Po))+'};')
    Ut,At,Pt,et,Pf,*_=titre(); ecrit_bin('titre.bin',mots(Ut).astype('>u4').tobytes()); print('titre :',len(Ut),'tuiles, ecart',round(float(et),4))
    C.append('const U16 TITRE_CARTE[700]={'+','.join(str(int(x)) for x in At)+'};'); C.append('const U16 TITRE_PAL[32]={'+','.join(map(str,Pt))+'};')
    KA,KP=ideogrammes(); Uf,Af=fond_titre(Pf,Ut); ecrit_bin('ideo.bin',mots(np.concatenate([KA[0][0],KA[1][0]])).astype('>u4').tobytes()); ecrit_bin('fond_titre.bin',mots(Uf).astype('>u4').tobytes()); print('ouverture :',len(KA[0][0]),'+',len(KA[1][0]),'tuiles d ideogrammes,',len(Uf),'tuiles en plus de celles du titre')
    for nom,v in (('IDEO0_CARTE[700]',KA[0][1]),('IDEO1_CARTE[700]',KA[1][1]),('FTITRE_CARTE[700]',Af)): C.append(f'const U16 {nom}={{'+','.join(str(int(x)) for x in v)+'};')
    C.append('const U16 IDEO_PAL[16][16]={'+','.join('{'+','.join(map(str,q))+'}' for q in KP)+'};')
    # etoiles : 1 ou 2 points chacune, posees sur le plan A ; une tuile par case, partagee par retournement quand il n'y a qu'un point
    F={f.lower():f for f in os.listdir(images.G)}; tu={}; TT=[]; L=[]
    for k in range(5):
        a=images.lire(F['star.00%d'%k])[0][0]; pts=[(x//2,y,int(min_d(md(PAL[a[y,x]])[None].astype(float),P2).argmin())+1) for y in range(4) for x in range(8) if a[y,x]!=255]
        for dy in range(8):
            for dx in range(8):
                cases={}
                for x,y,c in pts: X,Y=x+dx,y+dy; cases.setdefault((X>>3,Y>>3),[]).append((X&7,Y&7,c))
                r=[]
                for (cx,cy),pp in cases.items():
                    g=np.zeros((8,8),np.uint8)
                    for x,y,c in pp: g[y,x]=c
                    for fl,z in enumerate((g,g[:,::-1],g[::-1],g[::-1,::-1])):
                        if z.tobytes() in tu: r.append((0x4000+cy*64+cx*2,tu[z.tobytes()]|fl<<11)); break
                    else: tu[g.tobytes()]=len(TT); r.append((0x4000+cy*64+cx*2,len(TT))); TT.append(g)
                while len(r)<2: r.append((0,0xFFFF))
                L.append(r)
    ecrit_bin('etoiles.bin',mots(np.array(TT)).astype('>u4').tobytes()); C.append('const U16 ETOILE[320][4]={'+','.join('{%d,%d,%d,%d}'%(*r[0],*r[1]) for r in L)+'};'); print('etoiles :',len(TT),'tuiles')
    open(os.path.join(R,'src','donnees.c'),'w').write('\n'.join(C)+'\n')
    open(os.path.join(R,'src','donnees.h'),'w').write(f"""/* genere par gen/decor.py */
#ifndef DONNEES_H
#define DONNEES_H
#include "jeu.h"
typedef struct {{ const U8 *tuiles; const U16 *carte; U16 pal[32]; }} NIVEAU;   /* carte : 32768 mots (+ le debut repete, pour la rangee a cheval) ; bits 0-9 tuile, 12 cache les etoiles, 13 palette */
extern const NIVEAU NIVEAUX[8]; extern const U8 DECORS[],CARTES[],ETOILES[],TRACE1[],TRACE2[],TRACE4[],TRACE7[]; extern const U16 PAL_TOUCHE[16];
extern const U16 ETOILE[320][4];   /* image*64+(y&7)*8+(x&7) : 2 fois (mot haut de l'ordre VDP pour la case 0 du plan A en C000, tuile) ; tuile 0xFFFF : rien */
#define PANNEAU_N {NPAN}
typedef struct {{ U8 x,y,pal; U32 coul; }} PCASE;   /* cases de texte du panneau (fenetre) : palette, couleur repetee sur 8 points */
typedef struct {{ U32 haut,bas; U16 dst; }} PTEXTE;   /* caractere du panneau (fenetre), sur deux tuiles a la suite : couleur (repetee sur 8 points) de ses 4 lignes du haut et du bas, adresse video */
#define PAN_N {len(CA)}
typedef struct {{ U32 tuiles[221][8]; U16 carte[3][312]; U32 fonds[PAN_N][16]; }} HABIT; extern const HABIT PANNEAU[5]; extern const U16 HAB_DST[7],HAB_PAL[16];   /* habillages du panneau : SIDE 0, 1, 2 en jeu, 1 et 2 au titre ; cartes : tout, CREDIT eteint, sans texte (titre) */
#define HAB_CADRE 214
#define PAN_ROUGE 0x{rouge*0x11111111:08X}
extern const PTEXTE PAN_CASES[PAN_N]; extern const U32 PAN_POLICE[{96+len(MINUS)}][8];
typedef struct {{ U16 dst,car; U32 coul; }} TXTG;           /* caractere du bilan : adresse video, numero dans PAN_POLICE, couleur */
#define TXT_N {TXT_N}
#define PORTAGE_N {PORT_N}
extern const U16 PORTAGE[PORTAGE_N];   /* ouverture : auteur du portage, mots du plan A */
extern const TXTG TXT_G[6][TXT_N]; extern const U16 TXT_TUILES[6][4][68];    /* [niveaux, fin][blanc, rouge, cyan, jaune][caractere - 32] : mot du plan A */
extern const PCASE TXT_COUL[4];                       /* blanc, bleu, cyan, jaune : palette et couleur, pour le titre et les reglages */
extern const U8 TITRE[]; extern const U16 TITRE_CARTE[700],TITRE_PAL[32];
#define TITRE_N {len(Ut)}
extern const U8 IDEO[],FOND_TITRE[]; extern const U16 IDEO0_CARTE[700],IDEO1_CARTE[700],FTITRE_CARTE[700],IDEO_PAL[16][16];   /* ouverture : ideogrammes (les tuiles du premier, puis du second), leurs palettes ; fond du titre : numeros a la suite de ceux de TITRE */
#define IDEO0_N {len(KA[0][0])}
#define IDEO1_N {len(KA[1][0])}
#define FTITRE_N {len(Uf)}
extern const U8 OMEDETO[]; extern const U16 OMEDETO_CARTE[700],OMEDETO_PAL[16],TXT_RANG[5];   /* fond du classement ; tuiles du rang, saisie du nom */
#define OMEDETO_N {len(Uo)}
#define ETOILES_N {len(TT)}
#define NOIR {noir}
#endif
""")
