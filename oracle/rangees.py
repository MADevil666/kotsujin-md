"""rangees.py REF original N : rejoue l'original et range dans ref/rangees_REF.pkl les rangees de la carte a l'ecran, image par image
rangees.py REF [N] : compare a decor_ligne() du portage (boucle du decor avant les boss : 1709, 0EE0)"""
import pickle,struct,sys,os,numpy as np
k=sys.argv[1]
if len(sys.argv)>2 and sys.argv[2]=='original':
    from pc98 import *
    N=int(sys.argv[3]); p=PC98(); p.reprend(pickle.load(open(f'etats/{k}.pkl','rb'))); R=[]
    def g(s,n):
        s.dessin=[]; T=struct.unpack('<50H',bytes(s.u.mem_read(0x1a000+0xE990,100))); df=s.rw(0xE50); a=s.rw(0x1520); b=s.rw(0x151c)
        def rg(l): return T[(((l-a if l>=a else l+b)&0xFFFF)>>3)%50]//56
        R.append([df]+[rg(199 if not i else 199+(df&7)-8*i) for i in range(25)]); return n<N
    p.images(g,400,0x956); pickle.dump(np.array(R,np.uint16),open(f'ref/rangees_{k}.pkl','wb')); print(k,len(R)); sys.exit()
from compresse import charge; R=charge(f'ref/rangees_{k}.pkl'); N=min(int(sys.argv[2]) if len(sys.argv)>2 else 99999,len(R)); sys.argv=['compare.py',k,str(N)]; faux=[]; vus=[0]
s=open('compare.py',encoding='utf8').read(); x="m.appel('jeu_image'); m.appel('jeu_anime')"; assert s.count(x)==1
def verifie(m,n):
    df=m.u16('defilpx'); L=struct.unpack('>50H',m.lire('lig',100)); r0=m.u16('lig_r'); o=R[n]; vus[0]+=1
    if df!=o[0]: faux.append((n,'defil',df,int(o[0]))); return
    b=[L[(m.u16('lig_n')+50-((r0-((df>>3)+i))&0x1FFF))%50] for i in range(24)]
    if b!=list(o[1:25]): faux.append((n,df,[(i,u,int(v)) for i,(u,v) in enumerate(zip(b,o[1:25])) if u!=v][:4]))
s=s.replace(x,"m.appel('jeu_image'); VERIF(m,n); m.appel('jeu_anime')"); exec(compile(s,'compare','exec'),{'__name__':'__main__','VERIF':verifie})
print(k,vus[0],'images,',len(faux),'rangees fausses',faux[:3],faux[-1:])
