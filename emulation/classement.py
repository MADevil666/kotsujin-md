"""classement.py a|b|c [port] : ecrans du classement et de la saisie dans l'original (np2kai), captures dans emulation/runPORT/
a : apres une demo, BEST 10 ; b : dernier vaisseau perdu au niveau 1 avec 60000 points ; c : fin du jeu (0C2E)"""
import sys,time,struct,os
from lancer import demarre
Q=sys.argv[1]; port=int(sys.argv[2]) if len(sys.argv)>2 else 6260+ord(Q)-97; p,e=demarre(port); D=os.path.abspath(f'run{port}').replace('\\','/'); k=0
def vue(t):
    global k
    e.shot(f'{D}/{Q}{k:02d}.bmp'); T=e.lmemseg(0xA000,0,4000); A=e.lmemseg(0xA200,0,4000); print('---',k,t)
    for y in range(25):
        l=''.join(chr(T[160*y+4*x+1]) if T[160*y+4*x]==0x56 else '?' if T[160*y+4*x]>1 or T[160*y+4*x+1] not in(0,32) else ' ' for x in range(40)); l+='  |'+''.join(chr(T[160*y+4*x+3]) if T[160*y+4*x+2]==0x56 else ' ' for x in range(40)).rstrip(); at={A[160*y+4*x] for x in range(40) if l[x] not in ' ?'}
        if l.strip(): print('%2d %-40s'%(y,l),' '.join('%02x'%a for a in at))
    k+=1
def w(a,b): e.cmd('lwmemseg %x %x %s'%(cs,a,b.hex()))
def rw(a): return struct.unpack('<H',e.lmemseg(cs,a,2))[0]
def stop(a,s=30):
    e.cmd('bp add %x %x'%(cs,a)); e.cmd('resume'); t=time.time()
    while time.time()-t<s:
        if e.cmd('waitbreak 3000').startswith('hit'): e.cmd('bp clear'); return
    raise SystemExit('pas arrive en %x, ip %s'%(a,e.regs()))
def touche(c): e.cmd('resume'); e.key(c,.12); time.sleep(.12)
try:
    e.cmd('nowait 1'); cs=None; t=time.time()
    while cs is None and time.time()-t<25:
        time.sleep(.02); c=e.regs()['cs']
        if e.lmemseg(c,0x100,8)==bytes.fromhex('0e17bc52ff8bdcc1'): cs=c
    print('CS %04x'%cs); stop(0x956); e.cmd('resume'); time.sleep(.5); e.cmd('pause'); print('niveau',rw(0xFB29),'image',rw(0x1680)); e.cmd('nowait 0')
    if Q=='a': e.cmd('resume'); touche(0x29); stop(0x3DE0); vue('BEST 10'); e.cmd('resume'); time.sleep(.3); e.cmd('pause'); vue('+0,3 s')
    else:
        stop(0x956)
        if Q=='b': w(0x1707,b'\0'); w(0x2CF0+0x14,struct.pack('<I',60000)); w(0x2CF0+0x4F,b'\0\x02'); w(0x2D3E,b'\0'); w(0x170D,b'\0')
        else: w(0x1707,b'\0'); w(0x2CF0+0x14,struct.pack('<I',60000)); w(0x7E1,b'\x06'); w(0x43C2,b'\4\0'); e.cmd('setreg eip c2e'); e.cmd('nowait 1')
        stop(0x3E1A,90); e.cmd('nowait 0'); vue('avant la saisie'); stop(0x3E73); vue('saisie'); e.cmd('resume'); time.sleep(.8); e.cmd('pause'); vue('+0,8 s')
        for c in (0x3C,0x3C,0x29,0x3B,0x29,0x29): touche(c)      # droite, Z, gauche...
        e.cmd('pause'); vue('lettres') 
        stop(0x3DE0,30); vue('BEST 10'); e.cmd('resume'); time.sleep(.3); e.cmd('pause'); vue('+0,3 s')
finally: p.kill()
