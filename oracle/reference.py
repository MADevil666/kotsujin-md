"""reference.py K [N] : joue la demo K dans l'oracle et range a chaque image l'etat memoire (plages ci-dessous) et la liste des dessins.
K = 0..3 ou nivN. Sortie : ref/K.pkl (etats par blocs de 500 images compresses) et ref/dessins_K.pkl ; ref/debut_K.bin = segments CS et ES de depart"""
import sys,pickle,time,os,zlib,numpy as np
from pc98 import *
PLAGES=[('c',0x1680,0x1700-0x1680),('c',0x1702,0x70B-0x702+0),('c',0x1763,0x680),('c',0x1E62,0x1F4),('c',0x2CF0,0x5E),('c',0x344E,10),('c',0x3578,1),('c',0x6AE8,0x1880),('c',0x89C8,0x400),
 ('c',0x91C8,0x800),('c',0x9B72,4),('c',0x9C76,0x100),('c',0x9F82,2),('c',0xA6B0,5),('c',0xAE06,12),('c',0xB40A,4),('c',0xB646,4),('c',0xC51A,4),('c',0xE50,17),('c',0xFAF4,4),('c',0xFB8E,2),('c',0xD98E,2),('c',0x4CEC,2),('c',0x16F2,2),
 ('e',0xC000,0x2990),('e',0xE9F4,0x700),('e',0xF2F4,0x300),('e',0xF5F4,0x380),('e',0xF974,0x60)]
class Ref:
    def __init__(s,k): d=pickle.load(open(f'ref/{k}.pkl','rb')); s.n,s.t,s.z=d['n'],d['taille'],d['z']; s.b=-1
    def __len__(s): return s.n
    def __getitem__(s,i):
        if i//500!=s.b: s.b=i//500; s.d=zlib.decompress(s.z[s.b])
        i%=500; return s.d[i*s.t:(i+1)*s.t]
if __name__=='__main__':
    a=sys.argv[1]; k=a if a[:3]=='niv' else 'demo'+a; N=int(sys.argv[2]) if len(sys.argv)>2 else 14000; p=PC98(); p.reprend(pickle.load(open(f'etats/{k}.pkl','rb'))); os.makedirs('ref',exist_ok=True)
    open(f'ref/debut_{k}.bin','wb').write(p.lire(0,0x10000)+p.es(0,0x10000)); L=[]; Z=[]; D=[]; t=time.time()
    def f(s,n):
        L.append(b''.join(s.lire(a,m) if q=='c' else s.es(a,m) for q,a,m in PLAGES)); D.append(s.dessin); s.dessin=[]
        if len(L)==500: Z.append(zlib.compress(b''.join(L),1)); L.clear()
        return n<N and not s.rb(0x170B)&0x7F
    p.images(f,400,0xBADF if k=='niv0' else 0x956); print(k,p.n,'images %.0fs'%(time.time()-t),'niveau',p.rw(0xFB29),'pos',p.rw(0x1702),'fin %02x'%p.rb(0x170B),'dernier ae10 %02x'%p.rb(0xAE10))
    tete={}
    for d in D[1:]:
        for o in d: tete[o[0]<<16|o[1]]=p.tete(o[0],o[1])
    if L: Z.append(zlib.compress(b''.join(L),1))
    pickle.dump(dict(n=p.n,taille=sum(n for _,_,n in PLAGES),z=Z),open(f'ref/{k}.pkl','wb')); pickle.dump((D,tete),open(f'ref/dessins_{k}.pkl','wb'))
