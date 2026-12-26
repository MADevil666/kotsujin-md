"""photo_demo.py [port] IMAGE... : demo 1 de l'original (np2kai), capture a ces numeros d'image ([1680]) -> runPORT/demo_N.png ; meme moment dans la ROM : megadrive/test/photo_demo.lua"""
import sys,time,struct,os
from lancer import demarre
from PIL import Image
port=int(sys.argv[1]); V=[int(x) for x in sys.argv[2:]]; p,e=demarre(port); D=os.path.abspath(f'run{port}').replace('\\','/')
def rw(a): return struct.unpack('<H',e.lmemseg(cs,a,2))[0]
try:
    e.cmd('nowait 1'); cs=None; t=time.time()
    while cs is None and time.time()-t<25:
        time.sleep(.02); c=e.regs()['cs']
        if e.lmemseg(c,0x100,8)==bytes.fromhex('0e17bc52ff8bdcc1'): cs=c
    t0=time.time(); vu=set()
    while time.time()-t0<80 and len(vu)<len(V):
        n,niv,pos=rw(0x1680),rw(0xFB29),rw(0x1702)
        w=[v for v in V if v not in vu and v-60<n<v]
        if niv==1 and w and time.time()-t0>8:
            e.cmd('bp add %x ed5'%cs); v=min(w); k=0
            while k<200:
                if not e.cmd('waitbreak 3000').startswith('hit'): break
                n=rw(0x1680); k+=1
                if n>=v: e.shot(f'{D}/d.bmp'); im=Image.open(f'{D}/d.bmp').convert('RGB'); im.save(f'{D}/demo_{v}.png'); print('image',n,'pos',rw(0x1702),im.size,'ecran',struct.unpack('<I',e.lmemseg(cs,0x16F0,4))[0],flush=True); vu.add(v); break
                e.cmd('resume')
            e.cmd('bp clear'); e.cmd('resume')
        else: time.sleep(.01)
    print('fini',time.time()-t0,'niveau',rw(0xFB29),'image',rw(0x1680))
finally: p.kill()
