"""disque.py : fabrique emulation/kotsujin.hdi (disque PC-98 amorcable) a partir de base_dos.hdi (MS-DOS seul repris)
et de ../sourcepc98 (jamais modifie). AIMEM et AMM386 sont HIMEM.SYS et EMM386.EXE recuperes apres effacement ;
le COMMAND.COM recupere (AOMMAND) est d'une autre version de DOS : celui de base_dos.hdi le remplace."""
import os,sys,struct
ICI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(ICI,'..','outils','pc98'))
from hdifs import Fat
SRC=os.path.join(ICI,'..','sourcepc98'); f=Fat(os.path.join(ICI,'base_dos.hdi')); d=bytearray(f.d)
def lire(n):
    c,e=f.lookup(n); return b''.join(bytes(f.d[f.coff(k):f.coff(k)+f.csz]) for k in f.chain(c))[:e[3]]
REN={'AIMEM':'HIMEM.SYS','AMM386':'EMM386.EXE'}; SANS={'ANEMYDAT','AOMMAND'}
L=[('IO.SYS',lire('IO.SYS'),0x27),('MSDOS.SYS',lire('MSDOS.SYS'),0x27)]
S={REN.get(n,n):open(os.path.join(SRC,n),'rb').read() for n in sorted(os.listdir(SRC)) if n not in SANS}
S['COMMAND.COM']=lire('COMMAND.COM')
L+=[(n,S.pop(n),0x20) for n in('COMMAND.COM','CONFIG.SYS','HIMEM.SYS','EMM386.EXE')]+[(n,b,0x20) for n,b in S.items()]
for k in range(f.nfat): d[f.fat_off+k*f.fatsz*f.bps:f.fat_off+(k+1)*f.fatsz*f.bps]=bytes(f.fatsz*f.bps)
d[f.root_off:f.data_off]=bytes(f.data_off-f.root_off)
fat=[0xFF8,0xFFF]; root=b''; heure=struct.pack('<HH',0,(1998-1980)<<9|2<<5|2)
for n,b,a in L:
    q=-(-len(b)//f.csz); p=len(fat); fat+=[p+i+1 for i in range(q-1)]+[0xFFF]
    d[f.coff(p):f.coff(p)+q*f.csz]=b.ljust(q*f.csz,b'\0'); nom,_,ext=n.partition('.')
    root+=nom.ljust(8).encode()+ext.ljust(3).encode()+bytes([a])+bytes(10)+heure+struct.pack('<HI',p,len(b))
t=bytearray(f.fatsz*f.bps)
for c,v in enumerate(fat):
    o=c*3//2; w=t[o]|t[o+1]<<8; w=(w&0xF|v<<4) if c&1 else (w&0xF000|v); t[o]=w&255; t[o+1]=w>>8
for k in range(f.nfat): d[f.fat_off+k*f.fatsz*f.bps:f.fat_off+(k+1)*f.fatsz*f.bps]=t
d[f.root_off:f.root_off+len(root)]=root
open(os.path.join(ICI,'kotsujin.hdi'),'wb').write(d); print(len(L),'fichiers,',len(fat)-2,'blocs')
