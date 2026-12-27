"""cd_son.py cd|sans : son d'une vraie partie (tir tenu) ; temoin : l'ouverture et le titre -> test/res/son_*.npz"""
import sys; sys.path.insert(0,'test'); from gpgx import *
m=sys.argv[1]; S=symboles('.'); a=S['etat']; j=Jeu('kotsujin.bin',m=='cd','son'+m); R=j.r; j.garde_son=True
niv=lambda k: np.abs(np.frombuffer(b''.join(j.son[k:]) or b'\0\0','<i2').astype(float)).mean()
W=[]
for i in range(2500):
    if R(a+12)==7 and i%8<4 and i>900: j.joy.add(3)
    else: j.joy.discard(3)
    k=len(j.son); j.trames(); W.append(niv(k))
    if R(a+12)==3: break
j.joy.clear(); j.trames(30); j.presse('START'); j.joy.add(B['A']); T=[]; n0=len(j.son); vu=0
for q in range(4000):
    k=len(j.son); j.trames(); T.append((R(a),R(a+12),niv(k)))
    if R(a)>900 or (vu:=vu+1 if q and T[-1][0]==T[-2][0] else 0)>60: break
np.savez(f'test/res/son_{m}.npz',W=np.array(W),T=np.array(T),pcm=np.frombuffer(b''.join(j.son[n0:]),'<i2'))
print(m,'ouverture',round(np.mean(W),1),'trames',len(T),'derniere image',R(a),'partie',round(np.mean([t[2] for t in T]),1),'max',round(max(t[2] for t in T),1))
