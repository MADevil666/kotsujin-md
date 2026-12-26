"""sim_z80.py : le vrai pilote Z80 et les vraies donnees, au cycle pres (attente cartouche reglable), pour chercher ce que l'emulateur ne montre pas : ecritures trop rapprochees dans le YM, etat du PSG apres le lancement d'un morceau.
python sim_z80.py MORCEAU_AVANT MORCEAU BRUITAGE [ATTENTE] [PHASES] [ANCIEN]"""
import re,sys,os,struct
D=os.path.dirname(os.path.abspath(__file__)); M=D+'/../megadrive/'
def pilote(p=M+'src/drv_xgm2.s'):
    t=open(p).read(); b=b''
    for l in re.findall(r'dc\.w\s+([0-9A-Fa-fx,]+)',t): b+=b''.join(struct.pack('>H',int(x,16)) for x in l.strip(',').split(','))
    return b
PAR=[bin(i).count('1')%2==0 for i in range(256)]
SZ=[(i&0xA8)|(0x40 if i==0 else 0) for i in range(256)]; SZP=[SZ[i]|(4 if PAR[i] else 0) for i in range(256)]
class Z:
    def __init__(s,code,rom,attente=0.):
        s.m=bytearray(0x2000); s.m[:len(code)]=code; s.rom=rom; s.att=attente; s.bank=0
        s.r=[0]*8; s.x=[0]*8; s.f=0; s.f_=0; s.a_=0; s.ix=s.iy=0; s.sp=0; s.pc=0; s.iff=0; s.ei=0; s.halt=0; s.t=0.; s.log=[]; s.ad=[0,0]; s.tb=0xC8; s.ta=0x3FF; s.reg=[[0]*256,[0]*256]; s.st=0; s.on=0; s.da=s.db=0.; s.irq=0; s.lu=0
    # B C D E H L (HL) A
    def rd(s,a):
        if a<0x4000: return s.m[a&0x1FFF]
        if a<0x6000: s.timers(); return s.st
        if a>=0x8000: s.t+=s.att; s.lu+=1; return s.rom[(s.bank<<15|a&0x7FFF)&0x3FFFFF] if (s.bank<<15|a&0x7FFF)<len(s.rom) else 0xFF
        return 0xFF
    def timers(s):
        while s.on&1 and s.t>=s.da: s.da+=(1024-s.ta)*144/2.142857; s.st|=1 if s.on&4 else 0
        while s.on&2 and s.t>=s.db: s.db+=(256-s.tb)*2304/2.142857; s.st|=2 if s.on&8 else 0
    def wr(s,a,v):
        if a<0x4000: s.m[a&0x1FFF]=v
        elif a<0x6000:
            p=a>>1&1; s.log.append((s.t,'d' if a&1 else 'a',p,v,s.pc))
            if not a&1: s.ad=[p,v]; return
            p,g=s.ad; s.reg[p][g]=v
            if p==0:
                if g==0x26: s.tb=v
                elif g==0x24: s.ta=s.ta&3|v<<2
                elif g==0x25: s.ta=s.ta&0x3FC|v&3
                elif g==0x27:
                    s.timers()
                    if v&1 and not s.on&1: s.da=s.t+(1024-s.ta)*144/2.142857
                    if v&2 and not s.on&2: s.db=s.t+(256-s.tb)*2304/2.142857
                    s.on=v; s.st&=~(v>>4&3)
        elif 0x6000<=a<0x6100: s.bank=s.bank>>1|(v&1)<<8
        elif a==0x7F11: s.log.append((s.t,'p',0,v,s.pc))
    def n(s): v=s.m[s.pc&0x1FFF]; s.pc=s.pc+1&0xFFFF; return v
    def nn(s): l=s.n(); return l|s.n()<<8
    def pop(s): v=s.rd(s.sp)|s.rd(s.sp+1&0xFFFF)<<8; s.sp=s.sp+2&0xFFFF; return v
    def push(s,v): s.sp=s.sp-2&0xFFFF; s.wr(s.sp,v&255); s.wr(s.sp+1&0xFFFF,v>>8)
    def bc(s): return s.r[0]<<8|s.r[1]
    def de(s): return s.r[2]<<8|s.r[3]
    def hl(s): return s.r[4]<<8|s.r[5]
    def cc(s,c): f=s.f; return (not f&0x40,f&0x40,not f&1,f&1,not f&4,f&4,not f&0x80,f&0x80)[c]
    def alu(s,o,v):
        a=s.r[7]; c=s.f&1
        if o<2: q=a+v+(c if o else 0); r=q&255; s.f=(SZ[r]|(q>>8)|((a^v^r)&16)|((~(a^v)&(a^r)&0x80)>>5)); s.r[7]=r
        elif o in(2,3,7):
            q=a-v-(c if o==3 else 0); r=q&255; s.f=SZ[r]|(q>>8&1)|((a^v^r)&16)|(((a^v)&(a^r)&0x80)>>5)|2
            if o!=7: s.r[7]=r
        else: r=a&v if o==4 else a^v if o==5 else a|v; s.r[7]=r; s.f=SZP[r]|(16 if o==4 else 0)
    def inc(s,v): r=v+1&255; s.f=s.f&1|SZ[r]|(16 if r&15==0 else 0)|(4 if v==0x7F else 0); return r
    def dec(s,v): r=v-1&255; s.f=s.f&1|SZ[r]|(16 if v&15==0 else 0)|(4 if v==0x80 else 0)|2; return r
    def cb(s,o,v):
        x,y=o>>6,o>>3&7
        if x==1: b=v&1<<y; s.f=s.f&1|16|(0 if b else 0x44)|(b&0x80); return None
        if x==2: return v&~(1<<y)
        if x==3: return v|1<<y
        c=s.f&1
        if y==0: k=v>>7; r=(v<<1|k)&255
        elif y==1: k=v&1; r=v>>1|k<<7
        elif y==2: k=v>>7; r=(v<<1|c)&255
        elif y==3: k=v&1; r=v>>1|c<<7
        elif y==4: k=v>>7; r=v<<1&255
        elif y==5: k=v&1; r=v>>1|v&0x80
        elif y==6: k=v>>7; r=(v<<1|1)&255
        else: k=v&1; r=v>>1
        s.f=SZP[r]|k; return r
    def add16(s,a,b): q=a+b; s.f=s.f&0xC4|(q>>16)|(q>>8&0x28)|((a^b^q)>>8&16); return q&0xFFFF
    def pas(s):
        if s.irq and s.iff and not s.ei: s.irq=0; s.iff=0; s.push(s.pc); s.pc=0x38; s.t+=13; return
        s.ei=0; o=s.n(); r=s.r
        if 0x40<=o<0x80:
            if o==0x76: raise SystemExit('HALT')
            d,q=o>>3&7,o&7
            if q==6: r[d]=s.rd(s.hl()); s.t+=7
            elif d==6: s.t+=7; s.wr(s.hl(),r[q])
            else: r[d]=r[q]; s.t+=4
            return
        if 0x80<=o<0xC0:
            q=o&7
            if q==6: v=s.rd(s.hl()); s.t+=7
            else: v=r[q]; s.t+=4
            s.alu(o>>3&7,v); return
        x,y,z=o>>6,o>>3&7,o&7
        if x==0:
            if z==0:
                if y==0: s.t+=4
                elif y==1: r[7],s.a_=s.a_,r[7]; s.f,s.f_=s.f_,s.f; s.t+=4
                else:
                    e=s.n(); e-=(e&128)<<1
                    if y==2: r[0]=r[0]-1&255; ok=r[0]; s.t+=1
                    else: ok=y==3 or s.cc(y-4)
                    if ok: s.pc=s.pc+e&0xFFFF; s.t+=12
                    else: s.t+=7
            elif z==1:
                if y&1: 
                    v=[s.bc,s.de,s.hl,lambda:s.sp][y>>1](); h=s.add16(s.hl(),v); r[4],r[5]=h>>8,h&255; s.t+=11
                else:
                    v=s.nn(); s.t+=10
                    if y==6: s.sp=v
                    else: r[y],r[y+1]=v>>8,v&255
            elif z==2:
                if y<4:
                    a=s.bc() if y<2 else s.de(); s.t+=7
                    if y&1: r[7]=s.rd(a)
                    else: s.wr(a,r[7])
                else:
                    a=s.nn()
                    if y==4: s.t+=16; s.wr(a,r[5]); s.wr(a+1,r[4])
                    elif y==5: s.t+=16; r[5]=s.rd(a); r[4]=s.rd(a+1)
                    elif y==6: s.t+=13; s.wr(a,r[7])
                    else: s.t+=13; r[7]=s.rd(a)
            elif z==3:
                i=y>>1; k=-1 if y&1 else 1; s.t+=6
                if i==3: s.sp=s.sp+k&0xFFFF
                else: v=(r[2*i]<<8|r[2*i+1])+k&0xFFFF; r[2*i],r[2*i+1]=v>>8,v&255
            elif z<6:
                g=s.inc if z==4 else s.dec
                if y==6: a=s.hl(); s.t+=11; s.wr(a,g(s.rd(a)))
                else: r[y]=g(r[y]); s.t+=4
            elif z==6:
                v=s.n()
                if y==6: s.t+=10; s.wr(s.hl(),v)
                else: r[y]=v; s.t+=7
            else:
                s.t+=4; a=r[7]; c=s.f&1
                if y==0: r[7]=(a<<1|a>>7)&255; s.f=s.f&0xC4|a>>7
                elif y==1: r[7]=a>>1|(a&1)<<7; s.f=s.f&0xC4|a&1
                elif y==2: r[7]=(a<<1|c)&255; s.f=s.f&0xC4|a>>7
                elif y==3: r[7]=a>>1|c<<7; s.f=s.f&0xC4|a&1
                elif y==5: r[7]=a^255; s.f|=0x12
                elif y==6: s.f=s.f&0xC4|1
                elif y==7: s.f=s.f&0xC4|(c^1)|c<<4
                else: raise SystemExit('DAA')
            return
        if z==0:
            if s.cc(y): s.pc=s.pop(); s.t+=11
            else: s.t+=5
        elif z==1:
            if not y&1:
                v=s.pop(); s.t+=10
                if y==6: r[7],s.f=v>>8,v&255
                else: r[y],r[y+1]=v>>8,v&255
            elif y==1: s.pc=s.pop(); s.t+=10
            elif y==3: r[:6],s.x[:6]=s.x[:6],r[:6]; s.t+=4
            elif y==5: s.pc=s.hl(); s.t+=4
            else: s.sp=s.hl(); s.t+=6
        elif z==2:
            a=s.nn(); s.t+=10
            if s.cc(y): s.pc=a
        elif z==3:
            if y==0: s.pc=s.nn(); s.t+=10
            elif y==1:
                c=s.n(); q=c&7; v=s.rd(s.hl()) if q==6 else r[q]; w=s.cb(c,v); s.t+=8 if q!=6 else 12 if c>>6==1 else 15
                if w is not None:
                    if q==6: s.wr(s.hl(),w)
                    else: r[q]=w
            elif y==5: r[2],r[3],r[4],r[5]=r[4],r[5],r[2],r[3]; s.t+=4
            elif y==6: s.iff=0; s.t+=4
            elif y==7: s.iff=1; s.ei=1; s.t+=4
            elif y==4: v=s.pop(); s.push(s.hl()); r[4],r[5]=v>>8,v&255; s.t+=19
            else: raise SystemExit('op %02X'%o)
        elif z==4:
            a=s.nn(); s.t+=10
            if s.cc(y): s.push(s.pc); s.pc=a; s.t+=7
        elif z==5:
            if not y&1: s.t+=11; s.push(r[7]<<8|s.f if y==6 else r[y]<<8|r[y+1])
            elif y==1: a=s.nn(); s.push(s.pc); s.pc=a; s.t+=17
            elif y==5: s.ed()
            else: s.dd(y==7)
        elif z==6: s.alu(y,s.n()); s.t+=7
        else: s.push(s.pc); s.pc=y*8; s.t+=11
    def ed(s):
        o=s.n(); r=s.r
        if o in(0xB0,0xB8,0xA0,0xA8):
            v=s.rd(s.hl()); s.t+=16; s.wr(s.de(),v); k=1 if not o&8 else -1
            for i in(2,4): w=(r[i]<<8|r[i+1])+k&0xFFFF; r[i],r[i+1]=w>>8,w&255
            w=s.bc()-1&0xFFFF; r[0],r[1]=w>>8,w&255; s.f=s.f&0xC1|(4 if w else 0)
            if o&16 and w: s.pc=s.pc-2&0xFFFF; s.t+=5
        elif o&0xC7==0x43:
            a=s.nn(); i=o>>4&3; s.t+=20
            if o&8:
                v=s.rd(a)|s.rd(a+1)<<8
                if i==3: s.sp=v
                else: r[2*i],r[2*i+1]=v>>8,v&255
            else: v=s.sp if i==3 else r[2*i]<<8|r[2*i+1]; s.wr(a,v&255); s.wr(a+1,v>>8)
        elif o in(0x4D,0x45): s.pc=s.pop(); s.t+=14; s.iff=s.iff
        elif o&0xC7==0x46: s.t+=8
        elif o==0x44: a=r[7]; r[7]=0; s.alu(2,a); s.t+=8
        elif o&0xC7==0x42:
            i=o>>4&3; v=s.sp if i==3 else r[2*i]<<8|r[2*i+1]; c=s.f&1; h=s.hl(); q=h+v+c if o&8 else h-v-c; w=q&0xFFFF; r[4],r[5]=w>>8,w&255
            s.f=(w>>8&0xA8)|(0 if w else 0x40)|(q>>16&1)|(0 if o&8 else 2); s.t+=15
        else: raise SystemExit('ED %02X a %04X'%(o,s.pc))
    def dd(s,iy):
        o=s.n(); r=s.r; I=s.iy if iy else s.ix
        def pose(v):
            if iy: s.iy=v
            else: s.ix=v
        if o==0x21: pose(s.nn()); s.t+=14
        elif o==0x22: a=s.nn(); s.t+=20; s.wr(a,I&255); s.wr(a+1,I>>8)
        elif o==0x2A: a=s.nn(); s.t+=20; pose(s.rd(a)|s.rd(a+1)<<8)
        elif o==0xE5: s.push(I); s.t+=15
        elif o==0xE1: pose(s.pop()); s.t+=14
        elif o==0xE9: s.pc=I; s.t+=8
        elif o in(0x23,0x2B): pose(I+(1 if o==0x23 else -1)&0xFFFF); s.t+=10
        elif o&0xCF==9: v=[s.bc(),s.de(),I,s.sp][o>>4]; pose(s.add16(I,v)); s.t+=15
        elif o==0xCB:
            d=s.n(); d-=(d&128)<<1; c=s.n(); a=I+d&0xFFFF; w=s.cb(c,s.rd(a)); s.t+=20 if c>>6==1 else 23
            if w is not None: s.wr(a,w)
        elif o in(0x36,0x34,0x35):
            d=s.n(); d-=(d&128)<<1; a=I+d&0xFFFF
            if o==0x36: v=s.n(); s.t+=19; s.wr(a,v)
            else: s.t+=23; s.wr(a,(s.inc if o==0x34 else s.dec)(s.rd(a)))
        elif o in(0x24,0x25,0x26,0x2C,0x2D,0x2E):
            h=not o&8; v=I>>8 if h else I&255; k=o&7; v=s.inc(v) if k==4 else s.dec(v) if k==5 else s.n(); s.t+=11 if k==6 else 8; pose(v<<8|I&255 if h else I&0xFF00|v)
        elif 0x40<=o<0xC0:
            d,q=o>>3&7,o&7
            if q==6 or (o<0x80 and d==6):
                e=s.n(); e-=(e&128)<<1; a=I+e&0xFFFF; s.t+=19
                if o>=0x80: s.alu(d,s.rd(a))
                elif q==6: r[d]=s.rd(a)
                else: s.wr(a,r[q])
            else:
                v=I>>8 if q==4 else I&255 if q==5 else r[q]; s.t+=8
                if o>=0x80: s.alu(d,v)
                elif d==4: pose(v<<8|I&255)
                elif d==5: pose(I&0xFF00|v)
                else: r[d]=v
        else: raise SystemExit('DD/FD %02X a %04X'%(o,s.pc))
    def va(s,t):
        p=s.pas
        while s.t<t: p()
MUS=0x1B4900
def adresses(rom,k):
    x=rom[MUS:MUS+0x400]; b=MUS+0x400+(x[2]<<8)+(x[3]<<16); return b+(x[0x200+2*k]<<8)+(x[0x201+2*k]<<16),b+(x[4]<<8)+(x[5]<<16)+(x[0x300+2*k]<<8)+(x[0x301+2*k]<<16)
def commande(z,rom,k):
    f,p=adresses(rom,k); C=commande.C; q=commande.P; z.m[q:q+4]=bytes([f>>8&255,f>>16,p>>8&255,p>>16]); z.m[C]=z.m[C]&~0x28|0x10
def bruits():
    t=open(M+'src/bruits.c').read(); g=lambda n:[int(x) for x in re.search(n+r'\[\d+\]=\{([^}]*)\}',t)[1].split(',')]; return bytes(g('BRUITS')),g('BRUIT_DEB')
