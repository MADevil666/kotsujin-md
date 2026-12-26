"""police2.py : comme police.py, caracteres 7680 a 769F (cadres du panneau, SIDE TEXT) -> extraction/police2.bin (32 x 32 octets)"""
import time,re,os
from lancer import demarre
p,e=demarre(6254); ICI=os.path.dirname(os.path.abspath(__file__))
try:
    e.cmd('nowait 1'); cs=None; t=time.time()
    while cs is None and time.time()-t<25:
        time.sleep(.02); c=e.regs()['cs']
        if e.lmemseg(c,0x100,8)==bytes.fromhex('0e17bc52ff8bdcc1'): cs=c
    time.sleep(6); B=b''
    for k in range(0x80,0xA0): L,R=re.search(r'L=(\w+) R=(\w+)',e.cmd('cg %x'%(k<<8|0x56))).groups(); B+=bytes.fromhex(L)+bytes.fromhex(R)
    a=e.lmemseg(0xA000,0x7F0,16); print(a.hex(' ')); open(os.path.join(ICI,'..','extraction','police2.bin'),'wb').write(B); print(len(B),sum(map(bool,B)))
finally: p.kill()
