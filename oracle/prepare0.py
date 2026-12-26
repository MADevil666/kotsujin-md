"""prepare0.py : lance l'original jusqu'a la premiere image de l'ouverture (BADF, niveau 0) et range l'etat dans etats/niv0.pkl ; ensuite reference.py niv0 1300"""
import time,pickle
from pc98 import *
t=time.time(); p=PC98(); p.txt=''
def va(a,m=50):
    p.u.emu_start(BASE+p.pc,BASE+a,timeout=int(m*1e6)); p.pc=p.u.reg_read(UC_X86_REG_IP); print('%04x'%p.pc,'%.1fs'%(time.time()-t),p.txt[-40:],flush=True); assert p.pc==a,hex(p.pc)
va(0x629); va(0xB943); p.va_config(); va(0xBADF)
pickle.dump(p.etat(),open('etats/niv0.pkl','wb')); print('niveau',p.rw(0xfb29),'alea',p.lire(0xc51a,4).hex(),'1707=%02x'%p.rb(0x1707),'1708=%02x'%p.rb(0x1708),'rang',p.rw(0x43c2),'fondu',p.rw(0xFB8E),p.rw(0xFB90),p.rw(0xFB92),p.rw(0xFB94),'170c',p.rb(0x170C))
