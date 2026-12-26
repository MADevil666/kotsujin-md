"""images.py : fichiers de GRAPHICS -> tableaux d'index (255 = transparent) ; planches de controle.
En-tete 16 octets : largeur, hauteur, 4 mots, 4 octets (o[13] = images - 1) ; puis par groupe de 16 points
10 octets : 4 plans + masque (gauche), 4 plans + masque (droite) ; 5 octets pour un reste de 8 points (routine 49CA)."""
import struct,os,sys,numpy as np
from PIL import Image,ImageDraw
ICI=os.path.dirname(os.path.abspath(__file__)); G=os.path.join(ICI,'data','graphics'); J=os.path.join(ICI,'data','game')
def palette(nom):
    b=open(os.path.join(J,nom),'rb').read(); return [tuple(v*17 for v in b[i:i+3]) for i in range(0,48,3)]
def lire(nom):
    d=open(os.path.join(G,nom),'rb').read(); w,h,a,b,c,e=struct.unpack_from('<6H',d); o=d[12:16]
    oc=w//8; n=o[1]+1; utile=n*h*oc*5
    m=np.frombuffer(d,np.uint8,utile,16).reshape(n,h,oc,5) if len(d)>=16+utile else None
    if m is None: raise ValueError((w,h,n,len(d)-16,utile))
    bits=np.unpackbits(m,axis=3).reshape(n,h,oc,5,8)
    im=sum(bits[:,:,:,p]<<p for p in range(4)); im=np.where(bits[:,:,:,4]==1,im,255).reshape(n,h,w).astype(np.uint8)
    return im,dict(w=w,h=h,n=n,mots=(a,b,c,e),oct=tuple(o),reste=len(d)-16-utile)
if __name__=='__main__':
    pal=palette('COTSUJIN.RGB'); L=[];pb=[]
    for f in sorted(os.listdir(G)):
        try:
            im,i=lire(f); L.append((f,im,i))
            if i['reste']: pb.append((f,i))
        except Exception as x: pb.append((f,str(x)))
    print(len(L),'images lues ;',sum(i['n'] for _,_,i in L),'vues ; anomalies',pb[:12],len(pb))
    dst=os.path.join(ICI,'planches'); os.makedirs(dst,exist_ok=True)
    W=1280; x=y=hl=0; k=0; pl=Image.new('RGB',(W,1600),(70,0,70)); dr=ImageDraw.Draw(pl)
    def sauve():
        global k
        pl.save(os.path.join(dst,f'sprites{k}.png')); k+=1
    for f,im,i in L:
        for j in range(min(i['n'],8)):
            w,h=i['w'],i['h']+(10 if j==0 else 10)
            w2=max(w,60 if j==0 else 0)
            if x+w2>W: x=0; y+=hl+2; hl=0
            if y+h>1600: sauve(); pl=Image.new('RGB',(W,1600),(70,0,70)); dr=ImageDraw.Draw(pl); x=y=hl=0
            if j==0: dr.text((x,y-1),f[:12],fill=(255,255,0))
            a=im[j]; rgb=np.zeros(a.shape+(3,),np.uint8); rgb[:]=(70,0,70)
            for c in range(16): rgb[a==c]=pal[c]
            pl.paste(Image.fromarray(rgb),(x,y+10)); x+=w2+2; hl=max(hl,h)
    sauve(); print(k,'planches')
