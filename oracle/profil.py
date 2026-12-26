"""profil.py REF DEBUT NB : cycles 68000 estimes par fonction (mots lus + acces memoire x4, plus mul/div/decalages/sauts), moyenne par image, % de trame NTSC (128000 cycles)"""
import sys,capstone,collections,bisect
import os; SANS=os.environ.get('SANS','').split()   # plans et allegements de main.c actifs, sauf SANS='vol_on ...'
A=sys.argv[:]; sys.argv=[A[0],A[1],A[2]]; D0=int(A[2]); NB=int(A[3])
src=open('compare.py',encoding='utf8').read(); i=src.index("    for n in range(N):\n"); j=src.index("        m.p8('touche'")
src=src[:i]+"    for n in range(D0+NB):\n        if n==0: m.u.mem_write(0x320000,bytes(0x3000)); m.p32('texte',0x320000); m.p32('corps_t',0x322000); [m.p16(v,int(v not in SANS)) for v in ('ray_on','exp_on','corps_on','exp_court','vol_on','ecl_court')]\n        if n==D0: branche()\n        if n>=D0-90 and os.environ.get('LOURDE'): m.p8('lourde',int(os.environ['LOURDE']))\n        if n>=D0-9: m.p8('texte_n',0); m.p8('bal_pret',1); m.p32('texte',0x320000)\n        PH[0]='logique'; m.p8('touche',trace[n]); m.appel('jeu_image'); PH[0]='affichage'; m.appel('jeu_anime')\n    bilan()\n"
from unicorn import *; from unicorn.m68k_const import *
PH=['']; BL=collections.Counter(); BN=collections.Counter(); TA={};C=collections.Counter();N_=collections.Counter()
def branche():
    cs=capstone.Cs(capstone.CS_ARCH_M68K,capstone.CS_MODE_BIG_ENDIAN|capstone.CS_MODE_M68K_000); cache={}
    S=sorted((a,n) for n,a in m.sym.items() if 0x1000<=a<0x100000); K=[a for a,_ in S]; cur=['']; adr=[0]; entree={a:n for a,n in S}
    def cout(ad,sz):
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
    def bloc(u,ad,sz,_):
        if ad not in cache: cache[ad]=(cout(ad,sz) if ad>=0x1000 and sz else 0,S[bisect.bisect_right(K,ad)-1][1] if ad>=0x1000 else '')
        c,f=cache[ad]; cur[0]=f; C[PH[0],f]+=c; adr[0]=ad; BL[ad]+=c; BN[ad]+=1; TA[ad]=sz
        if ad in entree: N_[PH[0],f]+=1
    def mem(u,t,ad,sz,v,_): k=4 if sz<4 else 8; C[PH[0],cur[0]]+=k; BL[adr[0]]+=k
    m.u.ctl_flush_tb(); m.u.hook_add(UC_HOOK_BLOCK,bloc); m.u.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,mem)
def bilan():
    for p in('logique','affichage'):
        t=sum(v for (q,_),v in C.items() if q==p)/NB; print(f'{p} : {t/1280:.0f} % de trame')
        for (q,f),v in sorted(((k,v) for k,v in C.items() if k[0]==p),key=lambda z:-z[1])[:13]: print(f'   {f:22} {v/NB/1280:5.1f} %  {N_[q,f]/NB:6.1f} appels/image')
def blocs(f,nb=9):
    cs=capstone.Cs(capstone.CS_ARCH_M68K,capstone.CS_MODE_BIG_ENDIAN|capstone.CS_MODE_M68K_000); S=sorted((a,n) for n,a in m.sym.items() if a<0x100000); d=m.sym[f]; e=min(a for a,_ in S if a>d)
    for a,c in sorted(((a,c) for a,c in BL.items() if d<=a<e),key=lambda z:-z[1])[:nb]:
        print(f'  {a:x} {c/NB/1280:.1f}% x{BN[a]/NB:.0f} :','; '.join(q.mnemonic+' '+q.op_str for q in cs.disasm(bytes(m.u.mem_read(a,TA[a])),a)))
exec(compile(src,'c','exec'))

for f in A[4:]: print(f); blocs(f)
