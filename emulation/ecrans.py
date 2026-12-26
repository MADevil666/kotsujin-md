"""ecrans.py SIDE [port] : ecrans hors jeu de l'original (np2kai) avec SIDE = 0 TEXT, 1 GRAPHIC 1, 2 GRAPHIC 2 : titre, CONFIG, partie, pause -> runPORT/eSIDE_*.bmp, planche eSIDE.png"""
import sys,time,struct,os,glob
from lancer import demarre
from PIL import Image
Q=int(sys.argv[1]); port=int(sys.argv[2]) if len(sys.argv)>2 else 6270+Q; p,e=demarre(port); D=os.path.abspath(f'run{port}').replace('\\','/'); k=0
for f in glob.glob(f'{D}/e*.bmp'): os.remove(f)
def vue(t):
    global k
    e.cmd('pause'); e.shot(f'{D}/e{Q}_{k:02d}.bmp'); print(k,t,'fondu',rw(0xFB8E),'niveau',rw(0xFB29),'trame',rw(0x16F0),flush=True); k+=1; e.cmd('resume')
def w(a,b): e.cmd('lwmemseg %x %x %s'%(cs,a,b.hex()))
def rw(a): return struct.unpack('<H',e.lmemseg(cs,a,2))[0]
def stop(a,s=20):
    e.cmd('bp add %x %x'%(cs,a)); e.cmd('resume'); t=time.time()
    while time.time()-t<s:
        if e.cmd('waitbreak 3000').startswith('hit'): e.cmd('bp clear'); return
    raise SystemExit('pas arrive en %x, ip %s'%(a,e.regs()))
def touche(c,d=.12): e.cmd('resume'); e.key(c,d); time.sleep(.15)
try:
    e.cmd('nowait 1'); cs=None; t=time.time()
    while cs is None and time.time()-t<25:
        time.sleep(.02); c=e.regs()['cs']
        if e.lmemseg(c,0x100,8)==bytes.fromhex('0e17bc52ff8bdcc1'): cs=c
    stop(0x61F); w(0x43C8,bytes([Q])); e.cmd('resume'); e.cmd('nowait 0')
    e.cmd('bp add %x 43d8'%cs); e.cmd('resume'); t=time.time()
    while time.time()-t<40:
        if e.cmd('waitbreak 300').startswith('hit'): break
        e.key(0x29,.08)
    e.cmd('bp clear'); e.cmd('resume'); time.sleep(1); vue('titre')
    touche(0x3D); touche(0x3D); touche(0x29); time.sleep(.6); vue('CONFIG')
    for i in range(9): touche(0x3D,.06)
    vue('CONFIG EXIT'); touche(0x29); time.sleep(1); vue('titre'); touche(0x29); time.sleep(.25); vue('depart'); time.sleep(5); vue('partie'); e.key(0x00,.12); time.sleep(.6); vue('pause (ESC)')
finally: p.kill()
L=[Image.open(f).convert('RGB').resize((480,300)) for f in sorted(glob.glob(f'{D}/e{Q}_*.bmp'))]; W=Image.new('RGB',(4*480,-(-len(L)//4)*300)); [W.paste(x,(i%4*480,i//4*300)) for i,x in enumerate(L)]; W.save(f'{D}/e{Q}.png'); print(W.size)
