"""decors.py : CHIPDATA/MAP_DATA -> images des niveaux et bilan de la conversion Megadrive.
Motif : 16x8 points en 640x200, 64 octets = 4 plans (B, R, V, I) de 8 mots. Carte : mots, 28 colonnes, rangee 0 en bas ;
bits 0-9 = motif, bit 12 = opaque (les etoiles passent derriere). Sur Megadrive : largeur / 2 -> une tuile 8x8 par motif."""
import os,sys,numpy as np
from PIL import Image
from images import palette,J,ICI
C=28
def niveau(n):
    d=np.fromfile(os.path.join(J,f'CHIPDATA.00{n}'),np.uint8).reshape(1024,4,8,2)
    b=np.unpackbits(d,axis=3).reshape(1024,4,8,16); ch=sum(b[:,p]<<p for p in range(4)).astype(np.uint8)
    m=np.frombuffer(open(os.path.join(J,f'MAP_DATA.00{n}'),'rb').read()+b'\0','<u2'); m=m[:len(m)//C*C].reshape(-1,C)
    return ch,m
def fin(m):
    """derniere rangee utile (le reste repete la derniere)"""
    r=len(m)
    while r>1 and (m[r-1]==m[r-2]).all(): r-=1
    return r
def rendu(ch,m): return ch[m&1023].transpose(0,2,1,3).reshape(-1,C*16)
if __name__=='__main__':
    dst=os.path.join(ICI,'planches'); os.makedirs(dst,exist_ok=True); pal=np.array(palette('COTSUJIN.RGB'),np.uint8)
    for n in range(8):
        ch,m=niveau(n); r=fin(m); im=pal[rendu(ch,m[:r][::-1])]
        demi=((im[:,0::2].astype(int)+im[:,1::2])//2).astype(np.uint8)      # 224 de large
        md=(demi.astype(int)*7+127)//255                                     # 3 bits par composante
        t=md.reshape(-1,8,C,8,3).transpose(0,2,1,3,4).reshape(-1,8,8,3).astype(np.uint8); s=set()
        for x in np.unique(t.reshape(len(t),-1),axis=0).reshape(-1,8,8,3):
            v=[x,x[:,::-1],x[::-1],x[::-1,::-1]]; s.add(min(y.tobytes() for y in v))
        fen=max(len(np.unique(m[i:i+28]&1023)) for i in range(0,max(1,r-28)))
        nc=max(len(np.unique(y.reshape(-1,3),axis=0)) for y in t); tot=len(np.unique(md.reshape(-1,3),axis=0))
        print(f'niveau {n}: {r} rangees, {len(np.unique(m[:r]&1023))} motifs, {len(s)} tuiles MD uniques (retournements compris), max {fen} motifs a l ecran, couleurs MD {tot}, max par tuile {nc}')
        H=1200; k=-(-len(demi)//H); pl=Image.new('RGB',(k*232,H),(70,0,70))
        for i in range(k): pl.paste(Image.fromarray(demi[max(0,len(demi)-(i+1)*H):len(demi)-i*H]),(i*232,0))
        pl.save(os.path.join(dst,f'niveau{n}.png'))
