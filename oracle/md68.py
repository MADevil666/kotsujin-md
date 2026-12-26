"""md68.py : execute la logique compilee pour 68000 dans Unicorn (memes octets que dans la ROM, sans la console)."""
import os,struct,re
from unicorn import *
from unicorn.m68k_const import *
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','megadrive','out','test')
class MD:
    def __init__(s):
        s.u=u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN); u.ctl_set_cpu_model(UC_CPU_M68K_M68000); u.mem_map(0,0x400000); u.mem_map(0xFFFF0000,0x10000)   # adresses courtes (.w) etendues a 32 bits
        d=open(os.path.join(R,'jeu.elf'),'rb').read(); ph,=struct.unpack('>I',d[28:32]); n,=struct.unpack('>H',d[44:46])
        for i in range(n):
            t,o,va,pa,fs,ms,fl,al=struct.unpack('>8I',d[ph+32*i:ph+32*i+32])
            if t==1 and fs: u.mem_write(va,d[o:o+fs])
        s.sym={l.split()[2]:int(l.split()[0],16) for l in open(os.path.join(R,'jeu.sym')) if len(l.split())==3}
    def appel(s,f,*a,max_s=5):
        u=s.u; sp=0xFFFFFF00; pile=struct.pack('>I',0x200)+b''.join(struct.pack('>I',x&0xffffffff) for x in a); u.mem_write(sp,pile); u.reg_write(UC_M68K_REG_A7,sp)
        u.emu_start(s.sym[f],0x200,timeout=int(max_s*1e6)); pc=u.reg_read(UC_M68K_REG_PC)
        if pc!=0x200: raise SystemExit(f'{f} arrete en {pc:x} ('+max((v,k) for k,v in s.sym.items() if v<=pc)[1]+')')
    def lire(s,nom,n,o=0): return bytes(s.u.mem_read(s.sym[nom]+o,n))
    def u16(s,nom): return struct.unpack('>H',s.lire(nom,2))[0]
    def p16(s,nom,v): s.u.mem_write(s.sym[nom],struct.pack('>H',v&0xffff))
    def p8(s,nom,v): s.u.mem_write(s.sym[nom],bytes([v&255]))
    def p32(s,nom,v): s.u.mem_write(s.sym[nom],struct.pack('>I',v&0xffffffff))
