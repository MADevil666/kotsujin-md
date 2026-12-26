"""images isolees : loin de la precedente ET de la suivante, alors que ces deux-la se ressemblent plus ; et images coupees (haut d'un ecran, bas d'un autre)"""
import glob,numpy as np; from PIL import Image; from concurrent.futures import ThreadPoolExecutor
F=sorted(glob.glob('p[0-9]_*.png')); L=lambda f:np.asarray(Image.open(f).convert('RGB').resize((160,112),Image.BOX)).astype(int)
with ThreadPoolExecutor(6) as e: I=list(e.map(L,F))
S=[]
for i in range(1,len(F)):
    t=int(F[i][3:8]); 
    if F[i][:2]!=F[i-1][:2] or int(F[i-1][3:8])!=t-1: continue
    l=abs(I[i]-I[i-1]).mean((1,2)); d=l.mean(); h,b=l[:56].mean(),l[56:].mean()
    if d>5: S.append((F[i],round(d,1),'haut',round(h,1),'bas',round(b,1)))
print(len(F),'images ;',len(S),'sauts'); [print(*x) for x in S]
