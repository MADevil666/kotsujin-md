"""budget.py : place des sprites sur Megadrive (largeur / 2, tuiles 8x8, retournements compris), en tout et par niveau (ENEMYPAT)."""
import os,numpy as np
from images import lire,G,J
def tuiles(im):
    n,h,w=im.shape; H=-(-h//8)*8; W=-(-w//16)*16; a=np.full((n,H,W),255,np.uint8); a[:,:h,:w]=im
    p=(a[...,0::2].astype(np.uint16)<<8)|a[...,1::2]; t=p.reshape(n,H//8,8,W//16,8).transpose(0,1,3,2,4).reshape(-1,8,8); s=set()
    for x in t:
        if (x==0xFFFF).all(): continue
        s.add(min(v.tobytes() for v in(x,x[:,::-1],x[::-1],x[::-1,::-1])))
    return s
T={f.lower():tuiles(lire(f)[0]) for f in os.listdir(G)}
tout=set().union(*T.values()); print('tous les sprites :',len(tout),'tuiles =',len(tout)*32//1024,'Ko non compresses')
for n in range(1,8):
    for v in 'AB':
        f=os.path.join(J,f'ENEMYPAT.0{n}{v}')
        if not os.path.exists(f): continue
        d=open(f,'rb').read(); L=[d[i:i+13].split(b'\0')[0].decode('latin1').lower() for i in range(2,len(d)-12,13)]; L=[x for x in L if x in T and x!='null']
        s=set().union(*(T[x] for x in L)); g=sorted(((len(T[x]),x) for x in set(L)),reverse=True)[:4]; print(f.split(os.sep)[-1],len(set(L)),'images,',len(s),'tuiles ; plus grosses',g)
