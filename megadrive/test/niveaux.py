import numpy as np,os,sys
O=59.923/56.424   # 100 % = vitesse de l'original
sys.path.insert(0,'../oracle'); T=[0,0]
from reference import PLAGES,Ref
def lire(b,ad):
    o=0
    for q,a,k in PLAGES:
        if q=='c' and a<=ad<a+k: return int.from_bytes(b[o+ad-a:o+ad-a+4],'little')
        o+=k
for n in range(1,8):
    if not os.path.exists(f'test/res/niv{n}.txt'): continue   # niveau pas encore mesure
    r=np.loadtxt(f'test/res/niv{n}.txt',np.int64).reshape(-1,11); t=r[1:,4]; c=(r[:,1]+r[:,2])/2.62; T[0]+=len(t); T[1]+=t.sum(); v=''
    f=f'../oracle/ref/niv{n}.pkl'
    if n in(1,3,5,6) and os.path.exists(f):
        cwd=os.getcwd(); os.chdir('../oracle'); R=Ref(f'niv{n}'); k=min(int(r[-1,0]),len(R)-1); q=r[r[:,0]==k]
        if len(q): v=f'; image {k} '+('identique a l original' if lire(R[k],0xC51A)==q[0,7] and lire(R[k],0x2D04)==q[0,6] else f'DIFFERENTE : score {q[0,6]} / {lire(R[k],0x2D04)}')
        os.chdir(cwd)
    a=r[:,10]; print(f'niveau {n} : allege {100*(a==2).mean():.0f} + {100*(a==6).mean():.0f} %, {len(r)} images, vitesse {100*O*len(t)/t.sum():.1f} %, en 1 trame {100*(t==1).mean():.0f} %, 3 et plus {100*(t>2).mean():.1f} % ; charge moyenne {c.mean():.0f} 95e {np.percentile(c,95):.0f} max {c.max():.0f} (logique {r[:,1].mean()/2.62:.0f} affichage {r[:,2].mean()/2.62:.0f}){v}')
    w=[(i*250,int(c[i*250:i*250+250].mean())) for i in range(len(r)//250)]; print('     tranches de 250 les plus lourdes :',sorted(w,key=lambda z:-z[1])[:5])
print(f'ensemble : vitesse {100*O*T[0]/T[1]:.1f} % de la cadence d origine')
