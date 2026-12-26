"""bilan.py NIV FLAGS [N] : fin de niveau provoquee des l'image 30, bilan et debut du niveau suivant, portage contre original : etat complet, textes, lettres, fondu, image par image.
FLAGS = 2D46 en hexa (1 vie perdue, 2 continue, 80 bombe). Depart : etats/nivNIV"""
import sys,pickle,struct,collections
from pc98 import *
from reference import PLAGES
A=sys.argv[:]; NIV=int(A[1]); FL=int(A[2],16); N=int(A[3]) if len(A)>3 else 1300; F0=30; RANG=int(A[4]) if len(A)>4 else 4
class Texte(PC98):
    def attente(s,u,acces,ad,taille,v,d):
        if 0xBB00<=u.reg_read(UC_X86_REG_IP)<0xBB40: return   # boucle du niveau 6 : une seule trame par image, comme en jeu
        super().attente(u,acces,ad,taille,v,d)
    def a(s,ad,f): return None if ad in(0xC023,0xBFB4,0xBFBF,0xC066,0xC088) else super().a(ad,f)
p=Texte(); p.reprend(pickle.load(open(f'etats/niv{NIV}.pkl','rb'))); p.wb(0x1707,p.rb(0x1707)&~0x80); p.ww(0x43C2,RANG); p.ww(0x9E55,p.rw(0x10000-0x628A+RANG))   # vitesse des boulettes du rang, comme robot.py
L=[]; X=[]; T=[]; fait=[0]; J=dict(b56=(0x2D46,FL),puces52=(0x2D42,37),puces53=(0x2D43,5),vies=(0x2D3F,3),bombes=(0x2D4A,4))
def releve():
    L.append(b''.join(p.lire(a,m) if q=='c' else p.es(a,m) for q,a,m in PLAGES)); T.append(bytes(p.u.mem_read(0xA0000,4000))+bytes(p.u.mem_read(0xA2000,4000)))
    X.append((p.rw(0xFB29),p.rb(0xAE10),p.rb(0xAE11),int.from_bytes(p.lire(0xAE06,4),'little'),p.rw(0xFB8E),p.rb(0x170A),p.es(0xF974,96),p.rw(0xB40A),p.lire(0x2CFC,6)))
def f():
    n=len(L)
    if n>=N or p.rb(0x170B)&0x7F: p.u.emu_stop(); return
    if n==F0 and not fait[0]:
        fait[0]=1; p.wb(0x170A,p.rb(0x170A)|1); [p.wb(a,v) for a,v in J.values()]; p.ww(0x2D38,123)
        if NIV==5: p.ww(0xFB94,0xFA0); p.ww(0xFB90,15); p.wb(0xAE10,0xFE)
        else:
            p.ww(0xFB92,1000); p.ww(0xFB94,0x1068); p.ww(0xFB90,0xFFEC); p.ww(0xFB8E,0x1068); u=p.u; sp=u.reg_read(UC_X86_REG_SP)-2; u.reg_write(UC_X86_REG_SP,sp); u.mem_write((u.reg_read(UC_X86_REG_SS)<<4)+sp,struct.pack('<H',0x956)); u.reg_write(UC_X86_REG_DS,CS); p.saute(0xB17A); return
    releve()
h=[p.a(0x956,f),p.a(0xBADF,f)]; fin=[0]; p.a(0xBB83,lambda:fin.__setitem__(0,len(L)) or p.u.emu_stop()); p.a(0x3E90,lambda:p.u.emu_stop())
p.u.emu_start(BASE+p.pc,BASE+0xFFFF,timeout=int(80e6)); print('original :',len(L),'images, fin',fin[0],'niveaux',sorted({x[0] for x in X}))
sys.argv=[A[0],f'niv{NIV}','2']; src=open('compare.py',encoding='utf8').read(); src=src[:src.index("    def dessins(L)")]
src+="""    R=collections.Counter(); m.p8('f1707',deb[0x1707]&~0x80); m.p16('rang',RANG); m.p16('vitbal',(-8,-4,0,4,8,24)[RANG>>1]); TXU=struct.unpack('>544H',m.lire('TXT_TUILES',1088)); INVS=[{v:(k//68,k%68+32) for k,v in enumerate(TXU[272*u:272*u+272]) if v} for u in(0,1)]; COUL={0:0xE1,1:0x41,2:0xA1,3:0xC1};
    bloq=0; cur=NIV; m.p8('credits',5)
    def carte(v):
        c_=open(f'../extraction/data/game/MAP_DATA.00{v}','rb').read().ljust(65536,b'\\0')[:65536]; m.u.mem_write(0x380000,np.frombuffer(c_+c_[:56],'<u2').astype('>u2').tobytes()); m.p32('decor_carte',0x380000)
    for n in range(len(L)):
        if n==F0:
            m.p8('f170a',m.lire('f170a',1)[0]|1); o=m.sym['jou']
            for k,v in ((38,FL),(34,37),(35,5),(31,3),(42,4)): m.u.mem_write(o+k,bytes([v]))
            m.u.mem_write(o+24,struct.pack('>H',123)); m.appel('fin_boss')
        x=X[n]; a=etat_ref(L[n]); b=etat_md(m); d=[]
        for k in a:
            if k[0]=='e' and k in b and k[1].isdigit() and (a[k]['f1']&0x400 or a[k]['f1']==0x2000):
                for z in('defil','fiche','vie','script','b1','b2','f2','tir','id','parent','vit'): b[k][z]=a[k][z]
        for k in sorted(set(a)|set(b)):
            if a.get(k)==b.get(k) or k=='debris' and a.get(k) is None: continue
            if isinstance(a.get(k),dict) and isinstance(b.get(k),dict): d+=[f'{k}.{z}: ref {a[k][z]} md {b[k].get(z)}' for z in a[k] if a[k][z]!=b[k].get(z)]
            else: d.append(f'{k}: ref {str(a.get(k))[:150]} md {str(b.get(k))[:150]}')
        y=(m.u16('niveau'),m.lire('bilan',1)[0],m.lire('b_attente',1)[0],P32(m,'b_total'),m.u16('fondu'),m.lire('f170a',1)[0])
        for i,q in enumerate(('niveau','etape','attente','total','fondu','170a')):
            if x[i]!=y[i] and not(q in('attente','total') and x[1]>=0xFE): d.append(f'{q}: ref {x[i]:x} md {y[i]:x}')
        if x[1]<8:
            E=m.lire('ecl',12*12); t=[struct.unpack('<HHBB',x[6][8*i:8*i+6]) for i in range(12)]; g=[struct.unpack('>HHBB',E[12*i:12*i+6]) for i in range(12)]
            if t!=g: d.append(f'lettres ref {t} md {g}')
        w=struct.unpack('>672H',m.lire('texte',1344)); t=T[n]; mal=[]; INV=INVS[x[0]==6]
        for r in range(21):
            for c in range(28):
                q=((2+r)*80+2*c)*2; ch=t[q+1] if t[q]==0x56 else 91 if t[q]==1 else 32; md=INV.get(w[32*r+c],(0,32)) if w[32*r+c] else (0,32)
                if ch!=md[1] or ch!=32 and COUL[md[0]]!=t[4000+q]&0xFD: mal.append((2+r,c,chr(ch),chr(md[1])))
        if mal: d.append(f'textes {len(mal)} : {mal[:4]}')
        R['images']+=1; R['bilan']+=x[1]<8; R['niv%d'%x[0]]+=1
        if d:
            bloq+=1; print(f'image {n} etape {x[1]:x} niveau {x[0]} :',' | '.join(d[:6])[:700])
            if bloq>=4: break
        m.p8('touche',trace[n] if n<0 else 0); m.appel('jeu_image'); m.appel('jeu_anime')
        if m.appel('bilan_suit') if False else (m.appel('bilan_suit'),m.u.reg_read(__import__('unicorn.m68k_const',fromlist=['x']).UC_M68K_REG_D0)&0xFF)[1]:
            if cur<5: cur+=1; m.appel('jeu_niveau',cur); m.p16('fondu',0); m.p16('fondupas',10); carte(cur)
            elif cur==5: cur=6; m.appel('jeu_finale'); carte(6)
            else: print('fin du jeu a l image',n+1,'; original',fin[0]); break
    print(NIV,A[2],dict(R),'score final',a['joueur']['score'],'differences' if bloq else 'IDENTIQUE')
"""
exec(compile(src,'c','exec'))
