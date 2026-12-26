"""nax.py : fait tourner le vrai pilote NAX.COM dans Unicorn avec une YM2608 simulee, et releve toutes les ecritures dans la puce, battement par battement.
Journal : liste de (t, bat, reg, val) ; t en secondes, bat = numero de l'interruption du timer, reg + 256 pour la seconde moitie de la puce."""
import os,struct,sys
from unicorn import *
from unicorn.x86_const import *
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); SRC=os.path.join(R,'sourcepc98'); DATA=os.path.join(R,'extraction','data')
CS=0x1000; SENT=0x0600; ZIK=0x4000; X86=dict(ax=UC_X86_REG_AX,bx=UC_X86_REG_BX,cx=UC_X86_REG_CX,dx=UC_X86_REG_DX,ds=UC_X86_REG_DS,es=UC_X86_REG_ES,cs=UC_X86_REG_CS,ss=UC_X86_REG_SS,sp=UC_X86_REG_SP,ip=UC_X86_REG_IP,fl=UC_X86_REG_EFLAGS,di=UC_X86_REG_DI,si=UC_X86_REG_SI)
CLK=3993600.
class NAX:
    def __init__(s,puce=2608,opt=b' -t -f6 -b00 -3',trace=False):
        s.u=u=Uc(UC_ARCH_X86,UC_MODE_16); u.mem_map(0,0x110000); s.puce=puce; s.trace=trace; s.log=[]; s.t=0.; s.bat=-1; s.reg=[0]*512; s.adr=[0,0]; s.txt=''; s.fich={}; s.nh=5; s.libre=0x6000; s.st=0; s.vec=0x14; s.fin=False; s.ports={}; s.ech=None
        u.mem_write(CS*16+0x100,open(os.path.join(SRC,'NAX.COM'),'rb').read()); u.mem_write(CS*16,b'\xcd\x20'); u.mem_write(CS*16+2,b'\x00\xa0'); u.mem_write(CS*16+0x80,bytes([len(opt)])+opt+b'\r'); u.mem_write(CS*16+0x2c,struct.pack('<H',0x900)); u.mem_write(0x9000,b'PATH=A:\\\0\0\1\0NAX.COM\0'); u.mem_write(SENT,b'\xf4'); u.mem_write(0x610,b'\xcf')
        for v in range(256): u.mem_write(4*v,struct.pack('<HH',0x610,0))
        u.hook_add(UC_HOOK_INTR,s.intr); u.hook_add(UC_HOOK_INSN,s.lire,None,1,0,UC_X86_INS_IN); u.hook_add(UC_HOOK_INSN,s.ecrire,None,1,0,UC_X86_INS_OUT)
        for r in('cs','ds','es','ss'): s[r]=CS
        s['sp']=0xFFFE; u.emu_start(CS*16+0x100,SENT,timeout=20000000)
        if not s.fin: raise SystemExit('NAX pas installe : ip %04x ; %s ; ports %s'%(s['ip'],s.txt,{hex(k):v for k,v in s.ports.items()}))
        s.log=[]
    def __getitem__(s,r): return s.u.reg_read(X86[r])
    def __setitem__(s,r,v): s.u.reg_write(X86[r],v)
    def lire(s,u,port,taille,d):
        s.ports[port]=s.ports.get(port,0)+1
        if port==0x188: return s.st
        if port==0x18A: a=s.adr[0]; return (1 if s.puce==2608 else 0) if a==0xFF else 0xFF if a==0x0F else (0xFF if s.puce==2608 else 0xFF) if a==0x0E else s.reg[a]
        if port==0x18C and s.puce==2608: return s.st
        if port==0x18E and s.puce==2608: return s.reg[256+s.adr[1]]
        if port in(0x00,0x08,0x02,0x0A): return 0
        return 0xFF if taille==1 else 0xFFFF
    def ecrire(s,u,port,taille,v,d):
        s.ports[port]=s.ports.get(port,0)+1; v&=255
        if port==0x188: s.adr[0]=v
        elif port==0x18C: s.adr[1]=v
        elif port in(0x18A,0x18E):
            b=port==0x18E; a=s.adr[b]
            if b and s.puce!=2608: return
            s.reg[a+256*b]=v
            if a==0x27 and not b: s.st&=~((v>>4)&3)
            s.log.append((s.t,s.bat,a+256*b,v))
    def intr(s,u,n,d):
        ax,bx,cx,dx=s['ax'],s['bx'],s['cx'],s['dx']; ah=ax>>8; ds=s['ds']<<4
        def rep(v,c=0): s['ax']=v; s['fl']=(s['fl']&~1)|c
        if n!=0x21:
            ip,cs=struct.unpack('<HH',u.mem_read(4*n,4))
            if (ip,cs)==(0x610,0):
                if n==0x20: s.fin=True; u.emu_stop()
                return
            s.pousse(s['fl'],s['cs'],s['ip']); s['cs']=cs; s['ip']=ip; return
        if s.trace: print('int21 %04x bx=%04x cx=%04x dx=%04x'%(ax,bx,cx,dx))
        if ah==0x3D:
            nom=bytes(u.mem_read(ds+dx,80)).split(b'\0')[0].decode('latin1').split('\\')[-1].upper(); c=os.path.join(SRC,nom); s.txt+='['+nom+']'
            if not os.path.isfile(c): return rep(2,1)
            s.nh+=1; s.fich[s.nh]=open(c,'rb'); return rep(s.nh)
        if ah==0x3E: s.fich.pop(bx,None); return rep(0)
        if ah==0x3F: b=s.fich[bx].read(cx); u.mem_write(ds+dx,b); return rep(len(b))
        if ah==0x35: ip,cs=struct.unpack('<HH',u.mem_read(4*(ax&255),4)); s['bx']=ip; s['es']=cs; return
        if ah==0x25: u.mem_write(4*(ax&255),struct.pack('<HH',dx,s['ds'])); return
        if ah==0x48: v=s.libre; s.libre+=bx; return rep(v)
        if ah in(0x49,0x4A): return rep(0)
        if ah==0x09: s.txt+=bytes(u.mem_read(ds+dx,400)).split(b'$')[0].decode('cp932','replace'); return
        if ah==0x02: s.txt+=chr(dx&255); return
        if ah in(0x31,0x4C): s.fin=ah==0x31; u.emu_stop(); return
        if ah==0x30: return rep(0x0005)
        if ah==0x19: return rep(0)
        if ah==0x47: u.mem_write(ds+s['si'],b'\0'); return rep(0)
        if ah in(0x0E,0x3B,0x1A,0x33,0x44): return rep(0)
        raise SystemExit('int21 %04x ; %s'%(ax,s.txt))
    def pousse(s,*w):
        for v in w: sp=(s['sp']-2)&0xffff; s['sp']=sp; s.u.mem_write((s['ss']<<4)+sp,struct.pack('<H',v&0xffff))
    def appel(s,n,**r):
        """int n, comme depuis un programme"""
        for k,v in r.items(): s[k]=v
        ip,cs=struct.unpack('<HH',s.u.mem_read(4*n,4)); s['ss']=0x3000; s['sp']=0xFFF0; s.pousse(0x202,0,SENT); s['cs']=cs; s['ip']=ip; s.u.emu_start((cs<<4)+ip,SENT,timeout=5000000)
        if s['ip']!=SENT or s['cs']!=0: raise SystemExit('int %02x : arret en %04x:%04x'%(n,s['cs'],s['ip']))
        return s['ax']
    def periodes(s): return 144*(1024-(s.reg[0x24]<<2|s.reg[0x25]&3))/7987200.,2304*(256-s.reg[0x26])/7987200.
    def joue(s,nom): s.u.mem_write(ZIK<<4,b'\0'*65536); s.u.mem_write(ZIK<<4,open(os.path.join(DATA,nom),'rb').read()); s.appel(0x60,ax=0x200); s.log=[]; s.t=0.; s.bat=-1; s.r27=0; return s.appel(0x60,ax=0x100,dx=ZIK)
    def irq(s):
        """avance jusqu'au prochain debordement de timer et sert l'interruption"""
        if s.ech is None: s.ech=[s.t+x for x in s.periodes()]
        m=s.reg[0x27]; act=[bool(m&1),bool(m&2)]; p=s.periodes()
        c=[s.ech[i] if act[i] else 1e9 for i in(0,1)]; i=0 if c[0]<=c[1] else 1
        if c[i]>1e8: raise SystemExit('aucun timer actif')
        s.t=c[i]; s.st|=1<<i; s.bat+=1; s.appel(s.vec); s.ech[i]=s.t+s.periodes()[i]; return i
if __name__=='__main__':
    n=NAX(trace=len(sys.argv)>1 and sys.argv[1]=='t'); print(n.txt.encode('ascii','replace').decode()); print({hex(k):v for k,v in n.ports.items()}); print('statut',n.appel(0x60,ax=0)&255)
    for v in range(256):
        ip,cs=struct.unpack('<HH',n.u.mem_read(4*v,4))
        if (ip,cs)!=(0x610,0): print('vecteur %02x -> %04x:%04x'%(v,cs,ip))
