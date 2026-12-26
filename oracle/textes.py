"""textes.py REF [N] : tout texte ecrit par l'original dans l'aire de jeu (colonnes 0 a 55), par image"""
import sys,pickle
from pc98 import *
class Texte(PC98):
    def a(s,ad,f): return None if ad in(0xC023,0xBFB4,0xBFBF,0xC066,0xC088) else super().a(ad,f)
p=Texte(); p.reprend(pickle.load(open(f'etats/{sys.argv[1]}.pkl','rb'))); N=int(sys.argv[2]) if len(sys.argv)>2 else 10500; av=[None]; k=[0]
def f(s,n):
    t=bytes(s.u.mem_read(0xA0000,4000))
    if t!=av[0]:
        av[0]=t; r=[(y,''.join(chr(t[(y*80+x)*2+1]) if t[(y*80+x)*2]==0x56 else ' ' for x in range(0,56,2)).rstrip(),hex(s.u.mem_read(0xA2000+y*160+20,1)[0])) for y in range(25)]; r=[z for z in r if z[1].strip()]
        if r and k[0]<6: k[0]+=1; print(sys.argv[1],n,r)
    return n<N and not s.rb(0x170B)&0x7F
p.images(f,100); print(sys.argv[1],p.n,'images')
