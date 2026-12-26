"""ouverture.py [port] : filme la sequence d'ouverture de l'original (B889) dans np2kai : une capture toutes les 24 images de la scene du niveau 0, puis a chaque etape des ideogrammes ; releve.txt = balayages (16F0) et fondu (FB8E)"""
import sys,time,struct,os
from lancer import demarre
port=int(sys.argv[1]) if len(sys.argv)>1 else 6270; p,e=demarre(port); D=os.path.abspath(f'run{port}').replace('\\','/'); J=open(f'{D}/releve.txt','w')
def rw(a): return struct.unpack('<H',e.lmemseg(cs,a,2))[0]
def bp(*a):
    e.cmd('bp clear')
    for x in a: e.cmd('bp add %x %x'%(cs,x))
def va(s=40):
    e.cmd('resume'); t=time.time()
    while time.time()-t<s:
        if e.cmd('waitbreak 3000').startswith('hit'): return e.regs()['ip'] if 'ip' in e.regs() else e.regs()['eip']&0xFFFF
    raise SystemExit('pas de point atteint, %s'%e.regs())
def note(q): t=f'{q} bal {rw(0x16F0)} img {rw(0x1680)} pos {rw(0x1702)} fondu {rw(0xFB8E)} pas {rw(0xFB90)} musique {rw(0xFB29)} op {e.lmemseg(cs,0xAE10,1).hex()} y {rw(0x1524)}'; print(t,file=J,flush=True)
try:
    e.cmd('nowait 1'); cs=None; t=time.time()
    while cs is None and time.time()-t<25:
        time.sleep(.02); c=e.regs()['cs']
        if e.lmemseg(c,0x100,8)==bytes.fromhex('0e17bc52ff8bdcc1'): cs=c
    e.pause(); bp(0xB943); va(); note('debut scene'); bp(0xBAF5,0xB946); n=0; lim=time.time()+70
    while True:
        a=va()
        if a==0xB946: note(f'fin scene n={n} cf {e.regs()}'); break
        if n%24==0: note(f'scene {n}'); e.shot(f'{D}/s{n:04d}.bmp')
        n+=1
        if time.time()>lim: note(f'arret n={n}'); break
    if a==0xB946:
        for q in(0xB95A,0xB960,0xB98E,0xB9AC,0xB9C0,0xB9D0,0xB9F5,0xBA13,0xBA23,0xBA26,0xBA46):
            bp(q); va(); note(f'etape {q:x}'); e.shot(f'{D}/e{q:x}.bmp')
finally: p.kill()
