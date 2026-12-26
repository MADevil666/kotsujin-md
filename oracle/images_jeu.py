"""images_jeu.py : releve dans l'original le nom de fichier de chaque image chargee et les tables du programme -> ref/images.json"""
import json,sys
from pc98 import *
k={}; p=PC98()
def charge():
    u=p.u; dx=u.reg_read(UC_X86_REG_DX); k[struct.unpack('<I',p.lire(0xF9C6,4))[0]]=bytes(u.mem_read(BASE+dx,24)).split(b'\0')[0].decode('latin1')
p.a(0x49CA,charge); p.u.emu_start(BASE+p.pc,BASE+0x727,timeout=20_000_000); p.pc=p.u.reg_read(UC_X86_REG_IP); assert p.pc==0x727
n=lambda si,ds:k.get(p.rw(ds)<<16|p.rw(si),'?')
T={'tirs':[n(0x2D5B+4*i,0x2D5D+4*i) for i in range(47)],'balles':[n(0x9D9C+2*i,0x9D82+2*i) for i in range(13)],'vaisseau':n(0x2D57,0x2D59),'mort':n(0x1684,0x1686),'eclairs':[n(0x16A4+4*i,0x16A6+4*i) for i in range(8)],
 'etoiles':[n(0x1690+4*i,0x1692+4*i) for i in range(5)],'debris':[n(0x16C4+4*i,0x16C6+4*i) for i in range(8)],'cadre':[n(0x16E4,0x16E6),n(0x16E8,0x16EA)],'motifs80':[n(0x8780+2*i,0x88A4+2*i) for i in range(0x80,0x92)]}
json.dump(T,open('ref/images.json','w'),indent=0); print(json.dumps(T))
