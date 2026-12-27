"""cd_objets.py N IMAGE 0 GRAINE cd|sans : ennemis, tirs, balles apres cette image -> test/res/obj_*.pkl"""
import sys,os; sys.path.insert(0,'test'); from gpgx import *
N,DE,AA,GR=map(int,sys.argv[1:5]); m=sys.argv[5]; S=symboles('.'); a=S['etat']; j=Jeu('kotsujin.bin',m=='cd',f'obj{N}{m}{DE}'); R=j.r
for i in range(1500):
    if R(a+12)==7 and i%8<4: j.joy.add(3)
    else: j.joy.discard(3)
    j.trames()
    if R(a+12)==3: break
j.joy.clear(); j.w(a+48,1)
while R(a)<20: j.trames()
j.w(a+34,GR>>16); j.w(a+36,GR); j.w(a+38,DE); j.w(a+32,N)
while R(a)>=20: j.trames()
V={'enn':7168,'occ':128,'tir':1664,'bal':2304,'jou':86,'eto':1664,'puc':2322,'deb':960,'tour_g':2}
if m=='cd':
    T={l.split()[2]:int(l.split()[0],16) for l in open('out/sub/sub.sym') if len(l.split())==3}; sb=open('out/sub/sub.bin','rb').read(); b=[x-0x10000 for x in memoire_sub(sb[0x4000:0x4100])];  b=[x-0x4000 for x in b]
    # la bonne : celle ou jou.score suit
    lis=lambda ad,n,q=0: np.frombuffer(C.string_at(b[q]+(ad&~1),n),'<u2').astype('>u2').tobytes()
else: T=S; lis=lambda ad,n,q=0: np.frombuffer(C.string_at(C.addressof(j.ram)+(ad&0xFFFF),n),'<u2').astype('>u2').tobytes()
while R(a+12)!=1: j.trames()
j.trames(5); img=T['image']
if m=='cd': q=[i for i in range(len(b)) if int.from_bytes(lis(img,2,i),'big')==R(S['image'])]; b=[b[q[0]]]
import pickle; pickle.dump(({DE:{k:lis(T[k],n) for k,n in V.items()}},T),open(f'test/res/obj_{m}_{DE}.pkl','wb'))
