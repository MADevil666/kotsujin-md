"""ouverture2.py [port] : fin de l'ouverture de l'original (np2kai) a vitesse reelle, de la fin de la scene (B95A) au titre : captures f*.bmp et releve2.txt (balayages 16F0, fondu, palette, glissement 1524, ip)"""
import sys,time,struct,os
from lancer import demarre
port=int(sys.argv[1]) if len(sys.argv)>1 else 6272; p,e=demarre(port); D=os.path.abspath(f'run{port}').replace('\\','/'); J=open(f'{D}/releve2.txt','w')
def rw(a): return struct.unpack('<H',e.lmemseg(cs,a,2))[0]
try:
    e.cmd('nowait 1'); cs=None; t=time.time()
    while cs is None and time.time()-t<25:
        time.sleep(.02); c=e.regs()['cs']
        if e.lmemseg(c,0x100,8)==bytes.fromhex('0e17bc52ff8bdcc1'): cs=c
    e.pause(); e.cmd('bp add %x %x'%(cs,0xB95A)); e.cmd('resume')
    for _ in range(20):
        if e.cmd('waitbreak 3000').startswith('hit'): break
    e.cmd('bp clear'); e.cmd('nowait 0'); t=time.time(); i=0
    while time.time()-t<38 and i<420:
        e.cmd('resume'); time.sleep(.028); e.pause(); print(i,'bal',rw(0x16F0),'fondu',rw(0xFB8E),'pas',rw(0xFB90),'pal %x'%rw(0xFB88),'y',rw(0x1524),'ip %x'%(e.regs()['eip']&0xFFFF),file=J,flush=True); e.shot(f'{D}/f{i:03d}.bmp'); i+=1
finally: p.kill()
