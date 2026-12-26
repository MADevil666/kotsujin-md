"""compare.py DEMO [N] : rejoue la demo dans le portage et compare l'etat complet a l'original, image par image. S'arrete a la premiere difference."""
import sys,struct,time,pickle,zlib,numpy as np
from collections import Counter
from md68 import MD
import re as re_; FUM_=int(re_.search(r'FUMEE_N (\d+)',open('../megadrive/src/sprites.h').read())[1])
from reference import PLAGES,Ref
nom=sys.argv[1]; ref=Ref(nom); N=min(len(ref),int(sys.argv[2]) if len(sys.argv)>2 else 99999); deb=open(f'ref/debut_{nom}.bin','rb').read()
pos={}; o=0
for q,a,n in PLAGES: pos[(q,a)]=(o,n); o+=n
class Etat:
    def __init__(s,b): s.b=b
    def oct(s,q,a,n):
        for (k,d),(o,m) in pos.items():
            if k==q and d<=a and a+n<=d+m: return s.b[o+a-d:o+a-d+n]
        raise KeyError((q,hex(a)))
    def w(s,a,q='c'): return struct.unpack('<H',s.oct(q,a,2))[0]
    def ws(s,a,n,q='c'): return struct.unpack(f'<{n}H',s.oct(q,a,2*n))
def etat_ref(b):
    e=Etat(b); r={}
    r['alea']=e.w(0xC51A)|e.w(0xC51C)<<16; r['image']=e.w(0x1680); r['position']=e.w(0x1702); r['defilpx']=e.w(0xE50); r['vitdef']=e.w(0x16F2)
    r['etoiles']=(e.w(0x344E),e.w(0x3450),e.w(0x3452),e.oct('c',0x3578,1)[0]); r['fondu']=e.w(0xFB8E); r['4ced']=e.oct('c',0x4CED,1)[0]; r['nid']=e.w(0xD98E)
    j=e.oct('c',0x2CF0,0x5E); r['joueur']=dict(x=e.w(0x2CF0),y=e.w(0x2CF2),ang=j[4],vue=j[5],b6=j[6],score=int.from_bytes(j[0x14:0x18],'little'),extend=int.from_bytes(j[0x18:0x1C],'little'),roulis=e.w(0x2D30),bombe=e.w(0x2D32),cible=e.w(0x2D34),bonus=e.w(0x2D36),b2=e.w(0x2D38),arme=j[0x4A],sub=j[0x4B],ta=j[0x4C],ts=j[0x4D],inv=j[0x4E],vies=j[0x4F],mort=j[0x50],delai=j[0x51],p=tuple(j[0x52:0x56]),tb=j[0x59],bombes=j[0x5A],boucl=j[0x5B],cpt=j[0x5C],msg=j[0x5D])
    occ=e.oct('c',0x6AE8,128)
    for i in range(128):
        if occ[i]==255: continue
        d=e.oct('c',0x6B68+48*i,48); w=struct.unpack('<24H',d); f1=w[15]
        r[f'e{i}']=dict(x=w[0],y=w[1],ang=d[4],vue=d[5],w6=w[3],vx=w[4],vy=w[5],defil=w[6],img=(w[7] if f1&0x26==0 else -1),fiche=w[8],vit=w[9],vie=w[10],touche=d[0x18],op=d[0x19],tempo=w[13],script=w[14],f1=f1,f2=w[16],tir=w[18],tirs=w[19],id=w[20],b1=d[0x2E],b2=d[0x2F],parent=((w[17]-0x6B68)//48 if f1&0x110 else -1))
        if f1&0x26:
            n=w[21]//2; r[f'e{i}']['segs']=e.ws(0x89C8+0x100*n,16)
    for i in range(104):
        d=e.oct('c',0x1763+16*i,16); w=struct.unpack('<8H',d)
        if w[7]!=0xFFFF: r[f't{i}']=(w[0],w[1],d[4],d[5],w[3],w[4],w[5],w[6],w[7])
    for i in range(5):
        w=struct.unpack('<9H',e.oct('c',0x1E62+18*i,18))
        if w[6]!=0xFFFF: r[f'l{i}']=w[:8]
    def liste(tete,suiv,f):
        L=[]; k=e.w(tete)
        while k!=0xFFFF and len(L)<200: L.append(f(k//2)); k=e.w(suiv+k,*(['e'] if suiv==0xF1F4 else []))
        return L
    r['balles']=liste(0x9B74,0x9C76,lambda i:e.ws(0x91C8+16*i,7))
    r['debris']=[x[:7]+(x[7]&0xffff,) for x in liste_c(e,0xB648,0xB6AA,lambda i:e.ws(0xF2F4+16*i,8,'e'))] if (('c',0xB646) in pos and ('c',0xB6AA) in pos) else None
    return r
def liste_c(e,t,s,f):
    L=[]; k=e.w(t)
    while k!=0xFFFF: L.append(f(k//2)); k=e.w(s+k)
    return L
def etat_md(m):
    r={}; S=m.sym; D=m.u32 if hasattr(m,'u32') else (lambda n:struct.unpack('>I',m.lire(n,4))[0]); u=m.u16
    r['alea']=D('alea'); r['image']=u('image'); r['position']=u('position'); r['defilpx']=u('defilpx'); r['vitdef']=u('vitdef'); r['etoiles']=(u('etost'),u('etocy'),u('etocx'),m.lire('etomode',1)[0]); r['fondu']=u('fondu'); r['4ced']=m.lire('cpt4ced',1)[0]; r['nid']=u('nid')
    j=m.lire('jou',50+44); x,y,ang,vue,b7,b6,score,ext,ro,bo,ci,b,b2=struct.unpack('>HHBBBBIIHHHHH',j[:26]); q=j[26:]
    r['joueur']=dict(x=x,y=y,ang=ang,vue=vue,b6=b6,score=score,extend=ext,roulis=ro,bombe=bo,cible=ci,bonus=b,b2=b2,arme=q[0],sub=q[1],ta=q[2],ts=q[3],inv=q[4],vies=q[5],mort=q[6],delai=q[7],p=tuple(q[8:12]),tb=q[15],bombes=q[16],boucl=q[17],cpt=q[18],msg=m.lire('jou',84)[83])
    occ=m.lire('occ',128); E=m.lire('enn',128*TE); dat=D('DAT'); sg=m.lire('segs',8*32*8)
    for i in range(128):
        if occ[i]==255: continue
        w=struct.unpack('>HHBBHHHHHIHHHBBHIHHIHHHHIBB',E[TE*i:TE*i+TU])
        x,y,ang,vue,w6,vx,vy,de,img,fi,vit,vie,vm,to,op,te,sc,f1,f2,pa,tr,ts,id_,se,su,b1,b2=w
        r[f'e{i}']=dict(x=x,y=y,ang=ang,vue=vue,w6=w6,vx=vx,vy=vy,defil=de,img=(img if f1&0x26==0 else -1),fiche=(fi-dat)&0xffff,vit=vit,vie=vie,touche=to,op=op,tempo=te,script=(sc-dat)&0xffff,f1=f1,f2=f2,tir=tr,tirs=ts,id=id_,b1=b1,b2=b2,parent=((pa-S['enn'])//TE if f1&0x110 else -1))
        if f1&0x26: r[f'e{i}']['segs']=seg(sg[256*se:256*se+32])
    T=m.lire('tir',104*16)
    for i in range(104):
        x,y,a,v,w6,vx,vy,f,im=struct.unpack('>HHBBHHHHH',T[16*i:16*i+16])
        if im!=0xFFFF: r[f't{i}']=(x,y,a,v,w6,vx,vy,f,im)
    L=m.lire('las',5*18)
    for i in range(5):
        x,y,a,v,b7,b6,vi,pas,te,n,im=struct.unpack('>HHBBBBHHHHH',L[18*i:18*i+18])
        if te!=0xFFFF: r[f'l{i}']=(x,y,a|v<<8,b6|b7<<8,vi,pas,te,n)
    B=[]; k=D('balact')
    while k: x,y,a,v,w6,vx,vy,t,k=struct.unpack('>HHBBHHHHI',m.u.mem_read(k,18)); B.append((x,y,a|v<<8,w6,vx,vy,t))
    r['balles']=B; B=[]; k=D('debact')
    while k: x,y,a,v,w6,vx,vy,im,vi,fr,k=struct.unpack('>HHBBHHHHBBI',m.u.mem_read(k,20)); B.append((x,y,a|v<<8,w6,vx,vy,im*4,vi|fr<<8))
    r['debris']=B; return r
def seg(b):
    L=[]
    for i in range(4): x,y,a,v,w=struct.unpack('>HHBBH',b[8*i:8*i+8]); L+=[x,y,a|v<<8,w]
    return tuple(L)
TU=56; TE=56; CAT=Counter()
def cat(n): return 'balles' if n<13 else 'debris' if n<21 else 'eclairs' if n<29 else 'joueur' if n<31 else 'etoiles' if n<36 else 'tirs' if 38<=n<38+47 else 'ennemis'
P32=lambda m,n:struct.unpack('>I',m.lire(n,4))[0]
def lignes(m):
    import numpy as np; k=m.u16('nspr'); L=np.zeros(260,int); T=bytes(m.u.mem_read(P32(m,'sat'),8*k))
    for i in range(k):
        y,t,a,x=struct.unpack('>HHHH',T[8*i:8*i+8]); L[y-140+30:y-140+30+8*((t>>8&3)+1)]+=8*((t>>10&3)+1)
    return int(L[30:230].max())
if __name__=='__main__':
    t=time.time(); m=MD(); e0=etat_ref(ref[0]); cs=lambda a:struct.unpack('<H',deb[a:a+2])[0]
    niv=cs(0xFB29); m.p16('rang',cs(0x43C2)); m.p8('f1707',deb[0x1707]); m.p8('f1708',deb[0x1708]); m.p32('alea',e0['alea'])
    OPT=nom.endswith('o'); [m.p8(v,1) for v in('cad30','simple') if OPT]; m.appel('jeu_partie'); m.appel('jeu_niveau',niv); m.p16('fondupas',cs(0xFB90)); m.p16('fondu',cs(0xFB8E)); m.p16('fondumin',cs(0xFB92)); m.p16('fondumax',cs(0xFB94))
    if not niv: m.p32('alea',e0['alea']); m.p8('cpt4ced',0); m.u.mem_write(m.sym['jou']+12,bytes(4))   # ouverture : 0C61 n'est pas encore passe
    j=deb[0x2CF0:0x2D4E]; o=26   # une demo de niveau avance commence avec des armes deja montees
    for k,a in((0,0x4A),(1,0x4B),(2,0x4C),(3,0x4D),(4,0x4E),(5,0x4F),(16,0x5A),(17,0x5B),(18,0x5C)): m.u.mem_write(m.sym['jou']+o+k,j[a:a+1])
    import os; f=f'../extraction/data/game/TRACEDAT.00{niv}'; f=f'ref/trace_{nom}.bin' if os.path.exists(f'ref/trace_{nom}.bin') else f; trace=open(f if os.path.exists(f) else '../extraction/data/game/TRACEDAT.001','rb').read()
    N=min(N,len(ref)-1)   # la derniere image est deja la sequence de fin de demo (09F2)
    c_=open(f'../extraction/data/game/MAP_DATA.00{niv}','rb').read().ljust(65536,b'\0')[:65536]; m.u.mem_write(0x380000,np.frombuffer(c_+c_[:56],'<u2').astype('>u2').tobytes()); m.p32('decor_carte',0x380000)
    m.appel('aff_init',636,900-FUM_); D_,tete=pickle.load(open(f'ref/dessins_{nom}.pkl','rb')); IMh=m.lire('IM',444*58); fin='fin de la reference'; M=[]; ecarts=0; ex=''
    def dessins(L):   # (x,y,vue,l8,h) ; panneau et textes exclus, la puce CO2 a une vue tiree d'un reste de memoire dans l'original
        return Counter((o[3]&0xffff,o[4]&0xffff,o[2],tete[o[0]<<16|o[1]][0],tete[o[0]<<16|o[1]][1]) for o in L if (o[3],tete[o[0]<<16|o[1]][1])!=(0x4400,200))
    cr=0; EMP=0
    for n in range(N):
        e=Etat(ref[n]); im=e.w(0x1680)
        if im<cr or e.oct('c',0xAE10,1)[0]!=255: fin='niveau termine'; N=n; break
        cr=im
        a=etat_ref(ref[n]); b=etat_md(m); d=[]
        for k in a:   # bonus ramassables (5D62, 6A2A) : ces champs ne sont ni ecrits ni lus, ils gardent le contenu precedent de la place
            if k[0]=='e' and k in b and k[1].isdigit() and (a[k]['f1']&0x400 or a[k]['f1']==0x2000):
                for z in('defil','fiche','vie','script','b1','b2','f2','tir','id','parent','vit'): b[k][z]=a[k][z]
        for k in sorted(set(a)|set(b)):
            if a.get(k)==b.get(k): continue
            if k=='debris' and a.get(k) is None: continue
            if isinstance(a.get(k),dict) and isinstance(b.get(k),dict): d+=[f'{k}.{z}: ref {a[k][z]} md {b[k].get(z)}' for z in a[k] if a[k][z]!=b[k].get(z)]
            else: d.append(f'{k}: ref {str(a.get(k))[:230]} md {str(b.get(k))[:230]}')
        if d: print(f'{nom} niveau {niv} : difference a l image {n} (position {a["position"]})'); print('\n'.join(d[:14])); sys.exit(1)
        m.p8('touche',trace[n]); m.appel('jeu_image'); m.appel('jeu_anime') if not(OPT and n&1) else m.appel('jeu_passe')
        if OPT and n&1: continue
        if D_[n+1] is not None:
            k=m.u16('njrn'); J=struct.unpack(f'>{4*k}H',m.lire('journal',8*k)); H=lambda i:struct.unpack('>HH',IMh[58*i+8:58*i+12]); mine=Counter((J[4*i],J[4*i+1],J[4*i+3],*H(J[4*i+2])) for i in range(k)); r=dessins(D_[n+1])
            if mine!=r: ecarts+=1; ex=ex or f'image {n} : manque {list((r-mine).items())[:4]} en trop {list((mine-r).items())[:4]}'
        k_=(P32(m,'satp')-P32(m,'sat'))//8; m.p16('nspr',k_); EMP=zlib.crc32(np.array([(y-m.sym['SPR_TUILES'],z,w) for y,z,w in struct.iter_unpack('>IHH',m.lire('envois',8*m.u16('nenv')))],np.int64).tobytes(),zlib.crc32(bytes(m.u.mem_read(P32(m,'sat'),8*k_))+struct.pack('>H',m.u16('aff_perdus')>0)+m.lire('etoc',4*m.u16('neto'),864*m.u16('etopage')),EMP))
        M.append((m.u16('nspr')+m.u16('aff_perdus'),m.u16('tuiles_env'),m.u16('aff_manques'),lignes(m))); [CAT.update({cat(J[4*i+2]):1}) for i in range(k)]; m.p16('aff_perdus',0); m.p16('aff_manques',0)
    q=lambda i,f:sorted(x[i] for x in M)[min(len(M)-1,int(f*len(M)))]
    print(f'{nom} niveau {niv} : {N} images identiques ({fin}, {time.time()-t:.0f}s), position {a["position"]}, score {a["joueur"]["score"]} ; empreinte sprites {EMP:08x} ; dessins differents : {ecarts} {ex}')
    print(f'   sprites mediane {q(0,.5)} 95e {q(0,.95)} max {q(0,1)}, images > 80 : {100*sum(x[0]>80 for x in M)/len(M):.1f} % ; points/ligne 95e {q(3,.95)} max {q(3,1)}, > 320 : {100*sum(x[3]>320 for x in M)/len(M):.1f} % ; tuiles envoyees 95e {q(1,.95)} max {q(1,1)} ; vues reportees {sum(x[2] for x in M)} ; objets/image',{k:round(v/len(M),1) for k,v in CAT.most_common()})
