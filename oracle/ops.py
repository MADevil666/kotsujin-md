"""ops.py REF DEBUT NB : instructions de script traitees par ennemi() (voie lente) ; compiler avec OPT=-fno-inline-functions-called-once"""
import sys,collections,struct
A=sys.argv[:]; sys.argv=[A[0],A[1],A[2]]; D0=int(A[2]); NB=int(A[3]); C=collections.Counter()
src=open('compare.py',encoding='utf8').read(); i=src.index("    for n in range(N):\n")
src=src[:i]+"""    from unicorn import UC_HOOK_CODE; from unicorn.m68k_const import UC_M68K_REG_A7
    def h(u,ad,sz,_):
        s=struct.unpack('>I',u.mem_read(u.reg_read(UC_M68K_REG_A7)+4,4))[0]; d=bytes(u.mem_read(s,56)); t=struct.unpack('>H',d[28:30])[0]; f1=struct.unpack('>H',d[34:36])[0]
        C['%02X'%d[27]+(' attente' if t!=1 else '')+(' f1&2' if f1&2 else '')]+=1
    for n in range(D0+NB):
        if n==D0: m.u.ctl_flush_tb(); m.u.hook_add(UC_HOOK_CODE,h,begin=m.sym['ennemi'],end=m.sym['ennemi'])
        m.p8('touche',trace[n]); m.appel('jeu_image'); m.appel('jeu_anime')
"""
exec(compile(src,'c','exec')); print(nom,D0,' '.join(f'[{k}: {v/NB:.1f}]' for k,v in C.most_common(14)))
