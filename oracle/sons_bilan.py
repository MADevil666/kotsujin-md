"""sons_bilan.py NIV FLAGS N : comme bilan.py, avec la comparaison des appels sonores (musique du niveau, lancee par main.c, exclue : listee a part)"""
import sys
s=open('bilan.py',encoding='utf8').read()
s=s.replace("def releve():","SO=[]; CU=[]; rg=lambda r:p.u.reg_read(r)\np.a(0xB3BF,lambda:CU.append(rg(UC_X86_REG_DX)&255)); p.a(0xB3A7,lambda:CU.append(1000+(rg(UC_X86_REG_BX)&0xFFFF))); p.a(0xB3B9,lambda:CU.append(999))\ndef releve():\n    SO.append(list(CU)); CU.clear()",1)
s=s.replace("    bloq=0; cur=NIV;","    from unicorn import UC_HOOK_CODE; from unicorn.m68k_const import UC_M68K_REG_A7\n    S=[]; MS=[]; m.u.mem_write(0x3F0000,b'\\\\x4e\\\\x75'*16); m.p32('son',0x3F0000); m.p32('zik',0x3F0010); sp=lambda u:struct.unpack('>h',u.mem_read(u.reg_read(UC_M68K_REG_A7)+6,2))[0]; m.u.hook_add(UC_HOOK_CODE,lambda u,x,n,d:S.append(sp(u)),None,0x3F0000,0x3F0000); m.u.hook_add(UC_HOOK_CODE,lambda u,x,n,d:S.append(1000+sp(u)),None,0x3F0010,0x3F0010)\n    bloq=0; cur=NIV;",1)
s=s.replace("        x=X[n]; a=etat_ref","        MS.append(list(S)); S.clear(); x=X[n]; a=etat_ref",1)
s+="""
G=globals(); MS=G['MS']; n=min(len(MS),len(SO)); print('sons :',n,'images,',sum(map(len,SO[:n])),'appels ; differences',[(i,SO[i],MS[i]) for i in range(1,n) if sorted(SO[i])!=sorted(MS[i])][:12]); print('musiques original',[(i,x) for i in range(n) for x in SO[i] if x>=999],'portage',[(i,x) for i in range(n) for x in MS[i] if x>=999])
"""
exec(compile(s,'b','exec'))
