"""cd_ecrans.py : memes images avec et sans Mega-CD (test/res/photosN.npz, sans_photosN.npz) : points differents"""
import numpy as np
from PIL import Image
for n in range(1,8):
    try: a=np.load(f'test/res/photos{n}.npz'); b=np.load(f'test/res/sans_photos{n}.npz')
    except OSError: continue
    B={k:i for i,k in enumerate(b['n'])}; L=[]; al=0; ia,ib=a['im'],b['im']
    for i,k in enumerate(a['n']):
        if k not in B: continue
        j=B[k]; d=(ia[i]!=ib[j]).any(2).sum()
        if a['al'][i] or b['al'][j]: al+=1; continue
        L.append((int(d),int(k),i,j))
    L.sort(reverse=True); print(n,len(L),'images sans allegement,',sum(x[0]==0 for x in L),'egales ;',al,'allegees ; pires',[(x[1],x[0]) for x in L[:6]])
    for q,(d,k,i,j) in enumerate(L[:2]):
        if d: Image.fromarray(np.concatenate([ia[i],ib[j]],1)).save(f'test/res/ecart{n}_{q}.png')
