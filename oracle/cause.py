"""cause.py REF DEBUT NB : pourquoi morceaux_a rend la main (dernier bloc avant mvoir, position)"""
import sys,collections
s=open('profil.py',encoding='utf8').read()
s=s.replace("for f in A[4:]: print(f); blocs(f)","")
s=s.replace("def branche():","P=[0]; K=collections.Counter(); X=[]\ndef branche():\n    v=m.sym['mvoir']; lo=m.sym['morceaux_a']\n    def b(u,ad,sz,_):\n        if ad==v: K[P[0]-lo]+=1; X.append((P[0]-lo,)+tuple((u.reg_read(r)&65535)-((u.reg_read(r)&32768)<<1) for r in (UC_M68K_REG_D0,UC_M68K_REG_D1)))\n        P[0]=ad\n    m.u.ctl_flush_tb(); m.u.hook_add(UC_HOOK_BLOCK,b); return\ndef _x():",1)
exec(compile(s,'p','exec'))
print({hex(k):n/NB for k,n in K.items()}); print(X[:12],X[-12:])
