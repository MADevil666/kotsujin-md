"""mag.py : images MAG (titre, ouverture, OMEDETO) -> tableau d'indices 640x400 et palette du fichier"""
import struct,numpy as np
def mag(f):
    b=open(f,'rb').read(); i=b.index(b'\x1a')+1; h=b[i:]; x0,y0,x1,y1=struct.unpack('<4H',h[4:12]); oa,ob,sb,op,sp=struct.unpack('<5I',h[12:32]); pal=[(h[32+3*k+1],h[32+3*k],h[32+3*k+2]) for k in range(16)]
    x0&=~7; W=(x1|7)+1-x0; H=y1-y0+1; n=W//8; A=h[oa:ob]; B=h[ob:ob+sb]; P=np.frombuffer(h[op:op+sp],np.uint8); V=[(0,0),(1,0),(2,0),(4,0),(0,1),(1,1),(0,2),(1,2),(2,2),(0,4),(1,4),(2,4),(0,8),(1,8),(2,8),(0,16)]
    F=bytearray(n); o=np.zeros((H,W//4,2),np.uint8); ia=ib=ip=0; m=128                    # un mot de 16 bits = 4 points
    for y in range(H):
        for c in range(n):
            if A[ia]&m: F[c]^=B[ib]; ib+=1
            m>>=1
            if not m: m=128; ia+=1
        for c in range(n):
            for k,v in enumerate((F[c]>>4,F[c]&15)):
                x=2*c+k
                if v: dx,dy=V[v]; o[y,x]=o[y-dy,x-dx]
                else: o[y,x]=P[ip:ip+2]; ip+=2
    o=o.reshape(H,-1); return np.stack([o>>4,o&15],2).reshape(H,W),pal
def rgb(f): b=open(f,'rb').read(); return b
if __name__=='__main__':
    import sys; from PIL import Image
    for f in sys.argv[2:]:
        a,p=mag(f); im=Image.fromarray(np.array(p,np.uint8)[a]); im.save(sys.argv[1]+'/'+f.split('/')[-1]+'.png'); print(f,a.shape,p,len(np.unique(a)))
