"""cd_ecart.py : position, score et hasard, avec et sans Mega-CD, a chaque image"""
import numpy as np
for n in range(1,8):
    a,b=(np.loadtxt(f'test/res/{p}niv{n}.txt',np.int64) for p in('','sans_')); A={r[0]:tuple(r[5:8]) for r in a}; B={r[0]:tuple(r[5:8]) for r in b}; K=sorted(set(A)&set(B)); F=[k for k in K if A[k]!=B[k]]
    print(n,len(K),'images communes,',len(F),'differentes',[(k,A[k],B[k]) for k in F[:2]])
