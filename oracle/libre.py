"""libre.py NIV [empreinte N | profil DEBUT NB [routine...]] : le portage seul dans Unicorn, comme test/niveaux.sh (invincible, touches du niveau 1).
empreinte : somme de l'etat et des sprites toutes les 100 images, pour comparer deux versions la ou il n'y a pas de reference (niveau 7)"""
import sys,struct,zlib,collections,bisect,capstone,numpy as np
from md68 import MD
import re as re_; FUM_=int(re_.search(r'FUMEE_N (\d+)',open('../megadrive/src/sprites.h').read())[1])
from unicorn import *; from unicorn.m68k_const import *
A=sys.argv; NIV=int(A[1]); m=MD(); trace=open('../extraction/data/game/TRACEDAT.001','rb').read()
ARMES=[(0,-1,0,0),(0,-1,0,0),(1,1,1,0),(2,1,1,0),(3,2,0,2),(4,2,0,2),(5,0,0,0),(6,3,0,1)]
m.p16('rang',4); m.p8('f1707',0x81); m.p8('f1708',1); m.p32('alea',2225564115); m.appel('jeu_partie'); m.appel('jeu_niveau',NIV)
m.p16('fondu',0); m.p16('fondupas',10); m.p16('fondumin',0); m.p16('fondumax',1000); m.u.mem_write(m.sym['jou']+26,bytes(x&255 for x in ARMES[NIV]))
c=open(f'../extraction/data/game/MAP_DATA.00{NIV}','rb').read().ljust(65536,b'\0')[:65536]; m.u.mem_write(0x380000,np.frombuffer(c+c[:56],'<u2').astype('>u2').tobytes()); m.p32('decor_carte',0x380000); m.appel('aff_init',636,900-FUM_)
PH=['']
def image(n):
    PH[0]='l'; m.p8('touche',trace[n]); m.appel('jeu_image'); PH[0]='a'; m.appel('jeu_anime'); m.appel('bilan_suit')
def sat(): k=m.u16('nspr'); a,=struct.unpack('>I',m.lire('sat',4)); p,=struct.unpack('>I',m.lire('satp',4)); return bytes(m.u.mem_read(a,p-a))
if A[2]=='empreinte':
    N=int(A[3]); h=0
    for n in range(N):
        image(n); E=m.lire('enn',56*128); O=m.lire('occ',128); h=zlib.crc32(sat()+b''.join(E[56*i:56*i+16]+E[56*i+20:56*i+30]+E[56*i+34:56*i+38]+E[56*i+42:56*i+48] for i in range(128) if O[i]!=255)+m.lire('occ',128)+m.lire('alea',4)+m.lire('jou',60)+m.lire('tir',1664),h)
        k=m.u16('neto'); e,=struct.unpack('>I',m.lire('etocp',4)); h=zlib.crc32(bytes(m.u.mem_read(e,4*k)),h)
        if n%250==249: print(n+1,f'{h:08x}',struct.unpack('>I',m.lire('jou',4,8))[0],flush=True)
    sys.exit()
D0,NB=int(A[3]),int(A[4]); BL=collections.Counter(); BN=collections.Counter(); C=collections.Counter(); N_=collections.Counter(); TA={}
def cout(cs,ad,sz):
    x=sz//2*4
    for q in cs.disasm(bytes(m.u.mem_read(ad,sz)),ad):
        o=q.mnemonic.split('.')[0]
        if o in('mulu','muls'): x+=46
        elif o=='divu': x+=120
        elif o=='divs': x+=140
        elif o in('lsl','lsr','asl','asr','rol','ror','roxl','roxr'):
            p=q.op_str.split(',')[0]; x+=2+(2*int(p[2:],16) if p.startswith('#$') else 2*int(p[1:]) if p.startswith('#') else 10)+(2 if q.mnemonic.endswith('.l') else 0)
        elif o[0]=='b' and o not in('btst','bset','bclr','bchg'): x+=4
        elif o in('jsr','jmp','rts'): x+=4
        elif q.mnemonic.endswith('.l') and o in('add','sub','and','or','cmp','adda','suba','addq','subq'): x+=3
    return x
cs=capstone.Cs(capstone.CS_ARCH_M68K,capstone.CS_MODE_BIG_ENDIAN|capstone.CS_MODE_M68K_000); cache={}; import re
S=sorted((a,n) for n,a in m.sym.items() if 0x1000<=a<0x380000 and not re.match(r'(cv|vl)\d+$',n)); K=[a for a,_ in S]; ent={a:n for a,n in S}; cur=['']; adr=[0]; IMGc=[]; vues=m.sym['cv0']
def bloc(u,ad,sz,_):
    if ad not in cache: cache[ad]=(cout(cs,ad,sz) if ad>=0x1000 and sz else 0,'VUES' if vues<=ad<m.sym['CODE_VUES'] else S[bisect.bisect_right(K,ad)-1][1] if ad>=0x1000 else '')
    c,f=cache[ad]; cur[0]=f; C[PH[0],f]+=c; adr[0]=ad; BL[ad]+=c; BN[ad]+=1; TA[ad]=sz
    if ad in ent: N_[PH[0],ent[ad]]+=1
def mem(u,t,ad,sz,v,_): k=4 if sz<4 else 8; C[PH[0],cur[0]]+=k; BL[adr[0]]+=k
for n in range(D0): image(n)
m.u.ctl_flush_tb(); m.u.hook_add(UC_HOOK_BLOCK,bloc); m.u.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,mem)
for n in range(D0,D0+NB): image(n)
for p in 'la': print(p,f"{sum(v for (q,_),v in C.items() if q==p)/NB/1280:.0f} % de trame")
for (q,f),v in sorted(C.items(),key=lambda z:-z[1])[:46]: print(f"  {q} {f:22}{v/NB/1280:5.1f} % {N_[q,f]/NB:6.1f}")
for f in A[5:]:
    print(f); d=m.sym[f]; e=min(a for a,_ in S if a>d)
    for a,c in sorted(((a,c) for a,c in BL.items() if d<=a<e),key=lambda z:-z[1])[:30]:
        if c/NB/1280>=.1: print(f'  {a:x} {c/NB/1280:.1f}% x{BN[a]/NB:.0f} :','; '.join(q.mnemonic+' '+q.op_str for q in cs.disasm(bytes(m.u.mem_read(a,TA[a])),a))[:420])
