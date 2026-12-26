"""police.py : releve dans np2kai la police du jeu (caracteres speciaux 7620-767F, 16x16) -> extraction/police.bin (96 x 32 octets : 16 lignes gauche, 16 droite), et le clignotement du texte"""
import sys,time,re,os,struct
from lancer import demarre
p,e=demarre(6253); X=os.path.abspath('run6253/x.bmp').replace('\\','/'); ICI=os.path.dirname(os.path.abspath(__file__))
try:
    e.cmd('nowait 1'); cs=None; t=time.time()
    while cs is None and time.time()-t<25:
        time.sleep(.02); c=e.regs()['cs']
        if e.lmemseg(c,0x100,8)==bytes.fromhex('0e17bc52ff8bdcc1'): cs=c
    time.sleep(6); B=b''
    for k in range(0x20,0x80):
        L,R=re.search(r'L=(\w+) R=(\w+)',e.cmd('cg %x'%(k<<8|0x56))).groups(); B+=bytes.fromhex(L)+bytes.fromhex(R)
    open(os.path.join(ICI,'..','extraction','police.bin'),'wb').write(B); print(len(B),'octets')
    from PIL import Image
    e.cmd('nowait 0'); S=[]; t=time.time()
    while time.time()-t<12:
        e.pause(); b,=struct.unpack('<H',e.lmemseg(cs,0x16F0,2)); e.shot(X); e.resume(); im=Image.open(X).convert('RGB').crop((478,382,640,400)); S.append((b,sum(1 for q in im.getdata() if min(q)>200)>50)); time.sleep(.012)
    d=[(b,v) for i,(b,v) in enumerate(S) if i==0 or v!=S[i-1][1]]; print('bascules (balayage, visible) :',d[:30],len(S))
finally: p.kill()
