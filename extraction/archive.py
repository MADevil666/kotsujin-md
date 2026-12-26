"""archive.py : GAME.DAT et GRAPHICS -> data/game/*, data/graphics/*
Index : 12 octets de nom + position (32 bits) ; chaque fichier = taille (32 bits) + LZSS
(drapeaux bit faible d'abord, 1 = octet ; 0 = distance 12 bits - 1, longueur 4 bits + 3). Routines d'origine : D619, D6E5."""
import struct,os
ICI=os.path.dirname(os.path.abspath(__file__)); SRC=os.path.join(ICI,'..','sourcepc98')
def index(d):
    n=struct.unpack_from('<I',d,12)[0]
    e=[(d[i:i+12].split(b'\0')[0].decode('ascii'),struct.unpack_from('<I',d,i+12)[0]) for i in range(0,n,16)]
    return e
def decomp(d,p,fin):
    taille=struct.unpack_from('<I',d,p)[0]; p+=4; o=bytearray(); nb=0
    while len(o)<taille:
        if nb==0: f=d[p]; p+=1; nb=8
        nb-=1; b=f&1; f>>=1
        if b: o.append(d[p]); p+=1
        else:
            a,h=d[p],d[p+1]; p+=2; dist=a+((h>>4)<<8)+1
            for _ in range((h&15)+3): o.append(o[-dist] if dist<=len(o) else 0)
    return bytes(o[:taille]),p,len(o)-taille
def lire(nom):
    d=open(os.path.join(SRC,nom),'rb').read(); e=index(d); r={}
    for (n,p),(_,q) in zip(e,e[1:]+[('',len(d))]):
        if n and q>p: r[n]=decomp(d,p,q)+(q,)
    return r
if __name__=='__main__':
    for arc,dst in(('GAME.DAT','game'),('GRAPHICS','graphics')):
        os.makedirs(os.path.join(ICI,'data',dst),exist_ok=True); r=lire(arc); mal=[]
        for n,(o,p,trop,q) in r.items():
            open(os.path.join(ICI,'data',dst,n),'wb').write(o)
            if p!=q or trop: mal.append((n,p-q,trop))
        print(arc,len(r),'fichiers',sum(len(v[0]) for v in r.values()),'octets ; fins inexactes :',mal[:10],len(mal))
