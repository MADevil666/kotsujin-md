"""cases.py NIV TARME TSUB [N] : cases du plan A par image (etoiles + fumees)"""
import sys
Z=sys.argv[:]; N=int(Z[4]) if len(Z)>4 else 700; sys.argv=['libre.py',Z[1],'rien','0','0']; s=open('libre.py',encoding='utf8').read(); exec(compile(s[:s.index("if A[2]=='empreinte'")],'l','exec'))
L=[]
for n in range(N):
    m.u.mem_write(m.sym['jou']+26,bytes([6,3,int(Z[2]),int(Z[3])])); image(n); L.append(m.u16('neto')) if n>=120 else 0
    m.p16('neto',0) if 0 else 0
L.sort(); print(Z[1:4],'mediane',L[len(L)//2],'99e',L[len(L)*99//100],'max',L[-1])
