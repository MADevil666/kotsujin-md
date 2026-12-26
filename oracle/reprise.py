"""reprise.py oui|non [N] : niveau 1 sans tirer, dernier vaisseau ; CONTINUE ? (oui : nouvelle partie sur place ; non : GAME OVER, 280 images) contre l'original, image par image"""
import sys
OUI=sys.argv[1]=='oui'; N=sys.argv[2] if len(sys.argv)>2 else '900'
s=open('bilan.py',encoding='utf8').read(); sys.argv=['bilan.py','1','0',N]
i=s.index("    if n==F0 and not fait[0]:"); j=s.index("    releve()\nh=["); s=s[:i]+s[j:]
s=s.replace("p.wb(0x1707,p.rb(0x1707)&~0x80);","p.wb(0x1707,0); p.wb(0x2D3F,0); p.wb(0x170D,4);",1)
s=s.replace("if n>=N or p.rb(0x170B)&0x7F:","if n>=N or p.rb(0x170B)&0x3F:",1)
s=s.replace("h=[p.a(0x956,f)","""def question():   # 0CC3 : reponse immediate
    u=p.u; print('question a l image',len(L)); u.reg_write(UC_X86_REG_AX,0 if OUI else 1); sp=u.reg_read(UC_X86_REG_SP); u.reg_write(UC_X86_REG_SP,sp+2); u.reg_write(UC_X86_REG_IP,0xA4A)
p.a(0xCC3,question); p.a(0xC3A,lambda:p.u.emu_stop())
h=[p.a(0x956,f)""",1)
s=s.replace("m.p8('f1707',deb[0x1707]&~0x80);","m.p8('f1707',0); m.u.mem_write(m.sym['jou']+31,b'\\\\0'); perd=0;",1)
i=s.index("        if n==F0:\n            m.p8('f170a'"); j=s.index("        x=X[n]; a=etat_ref"); s=s[:i]+s[j:]
s=s.replace("        if m.appel('bilan_suit') if False","""        if not m.lire('f1708',1)[0]&1 and not perd:
            m.p16('fondumin',900); m.p16('fondupas',-10)
            if OUI_: m.appel('jeu_reprend')
            else: perd=1; m.p8('f170b',0x40); m.p8('f170a',m.lire('f170a',1)[0]|0x40); m.u.mem_write(m.sym['jou']+30,b'\\\\1'); m.u.mem_write(m.sym['jou']+32,b'\\\\1')
        if m.appel('bilan_suit') if False""",1).replace("OUI_",str(OUI))
exec(compile(s,'r','exec'))
