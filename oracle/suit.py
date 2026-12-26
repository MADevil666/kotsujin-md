"""suit.py REF DEBUT FIN CHAMP... : rejoue le portage sur REF et affiche l'octet jou+DECALAGE(hexa) a chaque changement"""
import sys
A=sys.argv[:]; sys.argv=[A[0],A[1],A[3]]; s=open('compare.py',encoding='utf8').read(); i=s.index("        if d: print("); j=s.index("sys.exit(1)",i)+len("sys.exit(1)")
s=s[:i]+"        z=[m.lire('jou',0x70)[int(q,16)] for q in A[4:]]\n        if n>=int(A[2]) and z!=globals().get('z0'): print(n,['%02x'%v for v in z]); globals()['z0']=z\n        if d and n>=int(A[3])-1: print(d[:3])"+s[j:]
exec(compile(s,'c','exec'))
