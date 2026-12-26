"""prepare_o.py nivN : meme depart que nivN, avec les options FRAME RATE 30 et EFFECT SIMPLE (ecritures de 48B1 a 48E4) -> etats/nivNo.pkl, a jouer par reference.py nivNo ; compare.py nivNo"""
import sys,pickle
from pc98 import *
k=sys.argv[1]; p=PC98(); p.reprend(pickle.load(open(f'etats/{k}.pkl','rb'))); p.wb(0x1707,p.rb(0x1707)|2); p.wb(0x170C,8); p.wb(0x42DB,8)
for t in(0x8880,0x89A4): a,b=p.rw(t+2),p.rw(t+4); p.ww(t+4,a); p.ww(t+6,b)
pickle.dump(p.etat(),open(f'etats/{k}o.pkl','wb')); print(k,'1707=%02x'%p.rb(0x1707))
