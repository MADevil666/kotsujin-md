"""panneau.py REF [N] : textes du panneau, portage contre original (memoire de texte du PC-98), image par image : caracteres et couleurs"""
import sys,pickle,struct,collections
from pc98 import *
A=sys.argv[:]; N=int(A[2]) if len(A)>2 else 2400; T=[]
class Texte(PC98):
    """le vrai code d'ecriture du texte, neutralise d'habitude"""
    def a(s,ad,f): return None if ad in(0xC023,0xBFB4,0xBFBF,0xC066,0xC088) else super().a(ad,f)
p=Texte(); p.reprend(pickle.load(open(f'etats/{A[1]}.pkl','rb')))
if len(A)>3: p.wb(0x2CF0+0x5C,0x26); p.wb(0x2CF0+0x5B,int(A[3],16)); p.ww(0x2CF0+0x5D,60)     # essai des messages : jauge presque pleine, message en cours
def f(s,n): T.append(bytes(s.u.mem_read(0xA0000,4000))+bytes(s.u.mem_read(0xA2000,4000))); return n<N and not s.rb(0x170B)&0x7F
p.images(f,60); deb=p
XY=[(72-2*i,7) for i in range(8)]+[(72-2*i,10) for i in range(8)]+[(58+2*i,13) for i in range(10)]+[(68+2*i,21) for i in range(5)]+[(76,22),(74,22)]
CO=[0x41]*8+[0xA1]*8+[0x41]*5+[0xC1]*3+[0xE1]*2+[0xE1]*5+[0xA1]*2
sys.argv=[A[0],A[1],str(N)]; src=open('compare.py',encoding='utf8').read(); src=src[:src.index("    for n in range(N):\n")]
src+="""    o=m.sym['jou']; m.p16('niveau',m.u16('niveau')); R=collections.Counter(); m.appel('pan_debut')
    if len(A)>3: m.u.mem_write(o+43,bytes([int(A[3],16),0x26]))
    m.u.mem_write(o+82,struct.pack('>H',60 if len(A)>3 else 0)); vus=set()
    for n in range(min(N,len(T)-1)):
        m.p8('touche',trace[n]); m.appel('jeu_image'); m.appel('jeu_anime'); v=m.lire('pan_voulu',36); t=T[n+1]; ec=[]
        for i,(x,y) in enumerate(XY):
            q=(y*80+x)*2; c=t[q+1]; c=32 if t[q]!=0x56 else c; k=t[4000+q]&0xFD; w=v[i]&127; k2=0x41 if v[i]&128 else CO[i]; vus.add(w)
            if c!=w or (w!=32 and k!=k2): ec.append((x,y,chr(c),hex(k),chr(w),hex(k2)))
        if ec: R['faux']+=1; R['faux']<4 and print(n,ec)
        R['images']+=1
    print(nom,dict(R),'caracteres vus',''.join(map(chr,sorted(vus))),'fin :',bytes(c&127 for c in v[:33]))
"""
exec(compile(src,'c','exec'))
