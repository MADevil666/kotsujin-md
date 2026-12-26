"""prepare.py nivN : idem pour le niveau N entier, joueur invincible (bit 0 de 1707, prevu dans le jeu) -> etats/nivN.pkl
prepare.py K : lance l'original jusqu'a la premiere image de la demo K (0..3 = niveaux 1,2,4,7) et range l'etat complet dans etats/demoK.pkl"""
import time,sys,pickle,os
from pc98 import *
a=sys.argv[1]; niv=int(a[3:]) if a[:3]=='niv' else 0; k=0 if niv else int(a); t=time.time(); p=PC98(); p.txt=''
def va(a,m=50):
    p.u.emu_start(BASE+p.pc,BASE+a,timeout=int(m*1e6)); p.pc=p.u.reg_read(UC_X86_REG_IP); print('%04x'%p.pc,'%.1fs'%(time.time()-t),p.txt[-40:],flush=True); assert p.pc==a
va(0x683); p.wb(0x43C7,1); p.va_config(); va(0x727); p.wb(0x7E2,k)
if niv:
    p.wb(0x723,niv); p.wb(0x1707,p.rb(0x1707)|1)
    if niv not in(1,2,4,7): import re; q=p.lire(0xAC00,0x100).index(bytes.fromhex('ba1917')); p.u.mem_write(BASE+0xAC03+q,bytes.fromhex('bb01009090'))   # pas de touches enregistrees pour ce niveau : celles du niveau 1
va(0x956); os.makedirs('etats',exist_ok=True); pickle.dump(p.etat(),open(f'etats/niv{niv}.pkl' if niv else f'etats/demo{k}.pkl','wb'))
print('niveau',p.rw(0xfb29),'alea',p.lire(0xc51a,4).hex(),'1707=%02x'%p.rb(0x1707),'rang',p.rw(0x43c2))
t=time.time(); p.images(lambda s,n:n<600)
print(p.n,'images %.1fs'%(time.time()-t),p.rw(0x1680),p.rw(0x1702),[x for x in range(128) if p.rb(0x6ae8+x)!=255],'score',p.rw(0x2d04))
