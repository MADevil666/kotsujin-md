"""cd_bilan.py [sans_] : vitesse, et score et hasard compares a l'original a chaque image (niveaux 1, 3, 5, 6 : memes touches)"""
import numpy as np,sys,os; sys.path.insert(0,'../oracle'); from reference import PLAGES,Ref
pre=sys.argv[1] if len(sys.argv)>1 else ''; O=59.923/56.424; T=[0,0]
def pos(ad):
    o=0
    for q,a,k in PLAGES:
        if q=='c' and a<=ad<a+k: return o+ad-a
        o+=k
A,S=pos(0xC51A),pos(0x2D04)
for n in range(1,8):
    f=f'test/res/{pre}niv{n}.txt'
    if not os.path.exists(f): continue
    r=np.loadtxt(f,np.int64); r=r[r[:,0].argsort(kind='stable')] if 0 else r; t=r[1:,4]; T[0]+=len(t); T[1]+=t.sum(); v=''
    if n in(1,3,5,6):
        c=os.getcwd(); os.chdir('../oracle'); R=Ref(f'niv{n}'); K=len(R); faux=[]; nb=0
        for q in r:
            k=int(q[0])
            if k<K:
                b=R[k]; nb+=1
                if int.from_bytes(b[A:A+4],'little')!=q[7] or int.from_bytes(b[S:S+4],'little')&0xFFFF!=q[6]: faux.append(k)
        os.chdir(c); v=f'; original : {nb-len(faux)} images identiques sur {nb}'+(f', premiere fausse {faux[0]}' if faux else '')
    a=r[:,10]; print(f'niveau {n} : {len(r)} images, vitesse {100*O*len(t)/t.sum():.1f} %, 3 trames et plus {100*(t>2).mean():.2f} %, allege {100*(a==2).mean():.0f}+{100*(a==6).mean():.0f} % ; moteur {r[:,1].mean()/2.62:.0f} (95e {np.percentile(r[:,1],95)/2.62:.0f}, max {r[:,1].max()/2.62:.0f}), reste {r[:,2].mean()/2.62:.0f} (max {r[:,2].max()/2.62:.0f}){v}')
print(f'ensemble : {100*O*T[0]/T[1]:.1f} %')
