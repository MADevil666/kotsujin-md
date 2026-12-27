"""cd_fige.py N IMAGE cd|sans : photo du jeu arrete exactement apres cette image -> test/res/fige_*.npy"""
import sys; sys.path.insert(0,'test'); from gpgx import *
N,I=map(int,sys.argv[1:3]); m=sys.argv[3]; S=symboles('.'); a=S['etat']; j=Jeu('kotsujin.bin',m=='cd',f'fige{N}_{I}{m}'); R=j.r
for i in range(1500):
    if R(a+12)==7 and i%8<4: j.joy.add(3)
    else: j.joy.discard(3)
    j.trames()
    if R(a+12)==3: break
j.joy.clear(); j.w(a+48,1)
while R(a)<20: j.trames()
G=2225564115; j.w(a+34,G>>16); j.w(a+36,G); j.w(a+38,I); j.w(a+32,N)
while R(a)>=20: j.trames()
while R(a+12)!=1: j.trames()
j.trames(20); p=j.photo(); np.savez(f'test/res/fige_{N}_{I}_{m}.npz',p=p,e=[R(a),j.r8(S['eto_masque']) if 'eto_masque' in S else -1])
