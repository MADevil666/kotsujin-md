"""pc98.py : fait tourner le vrai COTSUJIN.COM dans Unicorn (8086 + mini DOS + EMS), sans temps reel : reference exacte image par image.
Seuls l'ecran, le son, le clavier et la manette sont neutralises ; toute la logique est le code d'origine."""
import os,struct
from unicorn import *
from unicorn.x86_const import *
SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','sourcepc98')
CS=0x0800; BASE=CS<<4; FRAME=0xC000
class PC98:
    def __init__(s,demo=None):
        s.u=u=Uc(UC_ARCH_X86,UC_MODE_16); u.mem_map(0,0x110000)
        com=open(os.path.join(SRC,'COTSUJIN.COM'),'rb').read(); u.mem_write(BASE+0x100,com)
        u.mem_write(0x54d,b'\x40'); u.mem_write(BASE,b'\xcd\x20'); u.mem_write(0x19e,b'\x00\xd0'); u.mem_write(0xD000A,b'EMMXXXX0')
        for r in(UC_X86_REG_CS,UC_X86_REG_DS,UC_X86_REG_ES,UC_X86_REG_SS): u.reg_write(r,CS)
        u.reg_write(UC_X86_REG_SP,0xFFFE); s.pc=0x100; s.libre=CS+0x1000; s.fich={}; s.nh=5
        s.ems=[bytes(0x4000) for _ in range(64)]; s.map=[-1]*4; s.flip=0; s.blocs=0; s.sur={}; s.stop=None; s.txt=''; s.demo=demo; s.dessin=None
        u.hook_add(UC_HOOK_INTR,s.intr); u.hook_add(UC_HOOK_INSN,s.inp,None,1,0,UC_X86_INS_IN)
        # les boucles d'attente lisent le compteur de trames 16F0 ou le fondu FB8E : chaque lecture fait passer une trame
        u.hook_add(UC_HOOK_MEM_READ,s.attente,None,BASE+0x16F0,BASE+0x16F1); u.hook_add(UC_HOOK_MEM_READ,s.attente,None,BASE+0xFB8E,BASE+0xFB8F)
        s.a(0x0EB3,lambda:s.rb(0x1706) or s.vsync()); s.a(0x0E9B,s.cadence); s.a(0x3FBC,s.dessine); s.tetes={}; s.lot=0; s.a(0xA61B,s.motifs); s.a(0xBF95,lambda:s.ret(0)); s.a(0xBF62,lambda:s.ret(0xFFFF))
        s.a(0x062E,lambda:s.saute(0x683)); [s.a(x,lambda:s.ret()) for x in(0xC023,0xBFB4,0xBFBF,0xC066,0xC088,0xBC0C,0xBC6C)]; s.a(0xC010,lambda:s.ret()); s.a(0x1259,lambda:s.ret());
    # --- acces
    def rb(s,a): return s.u.mem_read(BASE+a,1)[0]
    def rw(s,a): return struct.unpack('<H',s.u.mem_read(BASE+a,2))[0]
    def wb(s,a,v): s.u.mem_write(BASE+a,bytes([v&255]))
    def ww(s,a,v): s.u.mem_write(BASE+a,struct.pack('<H',v&0xffff))
    def lire(s,a,n): return bytes(s.u.mem_read(BASE+a,n))
    def es(s,a,n): return bytes(s.u.mem_read((s.rw(0xD77C)<<4)+a,n))
    def a(s,ad,f): return s.u.hook_add(UC_HOOK_CODE,lambda u,x,n,d:f(),None,BASE+ad,BASE+ad)
    def saute(s,ip): s.u.reg_write(UC_X86_REG_IP,ip)
    def ret(s,ax=None):
        u=s.u; sp=u.reg_read(UC_X86_REG_SP); ip,=struct.unpack('<H',u.mem_read((u.reg_read(UC_X86_REG_SS)<<4)+sp,2)); u.reg_write(UC_X86_REG_SP,sp+2)
        if ax is not None: u.reg_write(UC_X86_REG_AX,ax)
        s.saute(ip)
    # --- materiel
    def inp(s,u,port,taille,d): s.flip^=0xFF; return s.flip
    def cadence(s):
        while (s.rw(0x16F0)-s.rw(0x1682))&0xffff<s.rw(0x167E): s.vsync()
    def attente(s,u,acces,ad,taille,v,d):
        ip=u.reg_read(UC_X86_REG_IP)
        if 0x0830<=ip<0x3000 or 0xBADF<=ip<0xBB40 or 0x9E00<ip<0xB880 or 0xC500<ip: return   # en jeu : une seule trame par image, comptee en 0EB3
        s.vsync()
    def vsync(s):
        s.ww(0x16F0,s.rw(0x16F0)+1); v=s.rw(0xFB90)
        if v:
            sg=lambda x:x-65536 if x>32767 else x
            n=sg((s.rw(0xFB8E)+v)&0xffff); h=sg(s.rw(0xFB94)); b=sg(s.rw(0xFB92))
            if n>h: n=h; s.ww(0xFB90,0)
            elif n<b: n=b; s.ww(0xFB90,0)
            s.ww(0xFB8E,n)
        if s.rb(0x1706)==0:
            k=1; e=s.rw(0xE50); d=(e-s.rw(0x1700))&0xffff
            if d>7: s.ww(0x16F4,d>>3); s.ww(0x1700,e-(d&7)); k=3
            s.wb(0x1706,k)
            v=(s.rw(0x151C)-s.rw(0xE54))%400; s.ww(0x151C,v); s.ww(0x1520,400-v if v>200 else 400)   # 15A7 : defilement de l'ecran (anneau de 400 lignes), lu par 0F9A pour cacher les etoiles
    def motifs(s):
        """A61B : autre lot d'images aux memes adresses ; les en-tetes sont rangees par lot (ds + 256 x lot)"""
        s.lot+=1
    def tete(s,ds,si):
        """en-tete d'une image : l (mots de 8 points), h, vues-1, type, periode ; adresse lineaire EMS = ds*16+si, comme 4260"""
        k=(ds<<16)|si
        if k not in s.tetes:
            lin=(ds&255)*65536+si; b=min(lin>>14,0x2C); o=lin-(b<<14); d=b''
            for i in range(4):
                g=b+i; d+=bytes(s.u.mem_read((FRAME<<4)+s.map.index(g)*0x4000,0x4000)) if g in s.map else s.ems[g]
            s.tetes[k]=struct.unpack_from('<HHHBBBB',d,o)   # l,h,taille,type,periode,vues-1,masque
        return s.tetes[k]
    def dessine(s):
        """remplace 3FBC : meme choix de vue et meme avance d'animation (42C4), aucun point trace"""
        u=s.u; ds,si=u.reg_read(UC_X86_REG_DS),u.reg_read(UC_X86_REG_SI); bp=u.reg_read(UC_X86_REG_BP); b=bytearray(u.mem_read(BASE+bp,8))
        ds+=s.lot<<8; l,h,_,ty,per,nv,m=s.tete(ds,si)
        if ty in(2,4,8):
            a=(b[6]+s.rb(0x42DB))&255
            if a<per: b[6]=a
            else:
                b[6]=a-per
                if ty==4:
                    v=(b[5]+b[7])&255
                    if v>nv: b[7]=-b[7]&255; v=(v+b[7])&255
                else:
                    v=(b[5]+1)&255
                    if v>nv: v=0 if ty==2 else nv
                b[5]=v
            v=b[5]
        elif ty==0: v=b[5]
        elif ty==6: v=((b[4]+3&255)>>3)&15
        elif ty==14: v=((b[4]+2&255)>>2)&15
        elif ty==16: v=((b[4]+4&255)>>3)&7
        elif ty==12: v=((b[4]+8&255)>>4)&7
        elif ty==10: v=b[5]=0 if b[4] in(0,64) else 2 if b[4]<64 else 1
        else: raise SystemExit('type %d'%ty)
        u.mem_write(BASE+bp,bytes(b))
        if s.dessin is not None: s.dessin.append((ds,si,v,struct.unpack_from('<h',b,0)[0],struct.unpack_from('<h',b,2)[0],u.reg_read(UC_X86_REG_CS),struct.unpack('<H',u.mem_read(BASE+u.reg_read(UC_X86_REG_SP),2))[0],s.rb(0xF9DE)))
        s.ret()
    def mappe(s,p,l):
        if s.map[p]==l: return
        u=s.u; b=(FRAME<<4)+p*0x4000
        if s.map[p]>=0: s.ems[s.map[p]]=bytes(u.mem_read(b,0x4000))
        s.map[p]=l; u.mem_write(b,s.ems[l])
    def intr(s,u,n,d):
        g=lambda r:u.reg_read(r); ax=g(UC_X86_REG_AX); ah=ax>>8; bx=g(UC_X86_REG_BX); cx=g(UC_X86_REG_CX); dx=g(UC_X86_REG_DX); ds=g(UC_X86_REG_DS)<<4
        def R(v,c=0): u.reg_write(UC_X86_REG_AX,v); f=g(UC_X86_REG_EFLAGS); u.reg_write(UC_X86_REG_EFLAGS,(f&~1)|c)
        if n==0x67:
            if ah==0x41: u.reg_write(UC_X86_REG_BX,FRAME)
            elif ah==0x43: u.reg_write(UC_X86_REG_DX,1)
            elif ah==0x42: u.reg_write(UC_X86_REG_BX,64); u.reg_write(UC_X86_REG_DX,64)
            elif ax==0x5000:
                si=g(UC_X86_REG_SI)
                for i in range(cx): l,p=struct.unpack('<HH',u.mem_read(ds+si+4*i,4)); s.mappe(p,l)
            elif ah==0x44: s.mappe(ax&3,bx)
            elif ah not in(0x53,0x45,0x40,0x46): raise SystemExit('EMS %04x'%ax)
            u.reg_write(UC_X86_REG_AX,0); return
        if n!=0x21: return
        if ah==0x3D:
            nom=bytes(u.mem_read(ds+dx,80)).split(b'\0')[0].decode('latin1').split(':')[-1].split('\\')[-1].upper(); c=os.path.join(SRC,nom)
            # config.dat et hi_score.dat ignores : reglages d'origine ; les fichiers ENEMYDAT.* a cote de l'archive sont bien lus en priorite, comme le jeu
            if nom in('CONFIG.DAT','HI_SCORE.DAT') or not os.path.isfile(c): return R(2,1)
            s.nh+=1; s.fich[s.nh]=open(c,'rb'); s.txt+=nom+' '; return R(s.nh)
        if ah==0x3E: s.fich.pop(bx,None); return R(0)
        if ah==0x3F: b=s.fich[bx].read(cx); u.mem_write(ds+dx,b); return R(len(b))
        if ah==0x42: s.fich[bx].seek(cx<<16|dx,ax&255); p=s.fich[bx].tell(); u.reg_write(UC_X86_REG_DX,p>>16); return R(p&0xffff)
        if ah==0x48: v=s.libre; s.libre+=bx; return R(v)
        if ah in(0x4A,0x25,0x3C,0x40): return R(cx if ah==0x40 else 9)
        if ah==0x35: return
        if ah==0x09: s.txt+=bytes(u.mem_read(ds+dx,80)).split(b'$')[0].decode('latin1'); return
        if ah==0x02: s.txt+=chr(dx&255); return
        if ah==0x4C: raise SystemExit('fin DOS : '+s.txt[-300:])
        raise SystemExit('int21 %04x'%ax)
    def va(s,jusque,max_s=120):
        """execute jusqu'a l'adresse (arret avant l'instruction)"""
        u=s.u; u.emu_start(BASE+s.pc if s.pc!=jusque else BASE+s.pc,BASE+jusque,timeout=int(max_s*1e6)); s.pc=u.reg_read(UC_X86_REG_IP)
        if s.pc!=jusque: raise SystemExit('arret en %04x au lieu de %04x ; %s'%(s.pc,jusque,s.txt[-300:]))
    def pas(s): s.va(s.pc+{0x956:3}[s.pc]) if s.pc in{0x956} else None
    REG=[UC_X86_REG_AX,UC_X86_REG_BX,UC_X86_REG_CX,UC_X86_REG_DX,UC_X86_REG_SI,UC_X86_REG_DI,UC_X86_REG_BP,UC_X86_REG_SP,UC_X86_REG_DS,UC_X86_REG_ES,UC_X86_REG_SS,UC_X86_REG_FS,UC_X86_REG_EFLAGS]
    def etat(s): return dict(mem=bytes(s.u.mem_read(0,0x110000)),reg=[s.u.reg_read(r) for r in s.REG],pc=s.pc,ems=s.ems,map=list(s.map),libre=s.libre,flip=s.flip)
    def reprend(s,e):
        s.u.mem_write(0,e['mem']); [s.u.reg_write(r,v) for r,v in zip(s.REG,e['reg'])]; s.u.reg_write(UC_X86_REG_CS,CS); s.pc=e['pc']; s.ems=list(e['ems']); s.map=list(e['map']); s.libre=e['libre']; s.flip=e['flip']
    def va_config(s):
        """option FRAME RATE 60 du jeu : une image dessinee par trame, animation 4, defilement moitie (memes ecritures que 4882)"""
        s.wb(0x1707,s.rb(0x1707)&~2); s.wb(0x170C,4)
    def images(s,f,max_s=50,debut=0x956):
        """appelle f(self,n) au debut de chaque image de jeu (0956 ; ouverture : BADF), depuis l'etat courant ; f rend False pour finir. Un seul emu_start : pas d'arret par adresse (peu fiable avec le cache d'Unicorn)"""
        s.n=0
        def c():
            r=f(s,s.n); s.n+=1
            if r is False: s.u.emu_stop()
        h=s.a(debut,c); s.u.emu_start(BASE+s.pc,BASE+0xFFFF,timeout=int(max_s*1e6)); s.u.hook_del(h); s.pc=s.u.reg_read(UC_X86_REG_IP)
