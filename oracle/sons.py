"""sons.py K [N] : appels sonores (bruitages B3BF, musiques B3A7, fondus B3B9) du portage contre ceux de l'original, image par image ; K = demoN ou nivN, comme compare.py"""
import sys,pickle; from collections import Counter; from pc98 import *
k=sys.argv[1]; N=int(sys.argv[2]) if len(sys.argv)>2 else 3000; p=PC98(); p.reprend(pickle.load(open(f'etats/{k}.pkl','rb'))); O=[]; cur=[]
rg=lambda r:p.u.reg_read(r)
p.a(0xB3BF,lambda:cur.append(rg(UC_X86_REG_DX)&255)); p.a(0xB3A7,lambda:cur.append(1000+(rg(UC_X86_REG_BX)&0xFFFF))); p.a(0xB3B9,lambda:cur.append(999))
def f(s,n): O.append(list(cur)); cur.clear(); s.dessin=[]; return n<N+1 and not s.rb(0x170B)&0x7F
p.images(f,400); O=O[1:]
src=open('compare.py',encoding='utf8').read(); a="t=time.time(); m=MD();"; assert a in src
src=src.replace(a,a+" from unicorn import UC_HOOK_CODE; from unicorn.m68k_const import UC_M68K_REG_A7; S=[]; m.u.mem_write(0x3F0000,b'\\x4e\\x75'*16); m.p32('son',0x3F0000); m.p32('zik',0x3F0010); sp=lambda u:struct.unpack('>h',u.mem_read(u.reg_read(UC_M68K_REG_A7)+6,2))[0]; m.u.hook_add(UC_HOOK_CODE,lambda u,x,n,d:S.append(sp(u)),None,0x3F0000,0x3F0000); m.u.hook_add(UC_HOOK_CODE,lambda u,x,n,d:S.append(1000+sp(u)),None,0x3F0010,0x3F0010); MD_=[]; TOT=O_;",1)
src=src.replace("m.appel('jeu_image'); m.appel('jeu_anime')","S.clear(); m.appel('jeu_image'); m.appel('jeu_anime'); MD_.append(list(S))",1)
sys.argv=['compare.py',k,str(N)]
g=dict(__name__='__main__',O_=O)
import io,contextlib; from unicorn.m68k_const import *
b=io.StringIO()
with contextlib.redirect_stdout(b): exec(compile(src,'c','exec'),g)
M=g['MD_']; n=min(len(M),len(O)); mal=[i for i in range(n) if sorted(M[i])!=sorted(O[i])]; ordre=sum(M[i]!=O[i] for i in range(n))-len(mal)
print(k,n,'images,',sum(map(len,O[:n])),'appels,',len(Counter(x for o in O[:n] for x in o)),'sons distincts ; images differentes :',len(mal),[(i,O[i],M[i]) for i in mal[:5]],'; ordre seul :',ordre,'| musiques',[(i,x) for i,o in enumerate(O[:n]) for x in o if x>=999][:6])
