import pickle,struct
import glob,re
A,B={},{}
for X,m in((A,'cd'),(B,'sans')):
    for f in glob.glob(f'test/res/obj_{m}_*.pkl'): X.update(pickle.load(open(f,'rb'))[0])
K=sorted(set(A)&set(B)); print(len(A),len(B),'communes',K)
ty={'enn':(56,[(0,16),(20,30),(34,38),(42,46),(54,56)]),'tir':(16,[(0,16)]),'bal':(18,[(0,14)]),'jou':(86,[(0,86)]),'occ':(1,[(0,1)]),'eto':(26,[(0,14)]),'puc':(18,[(0,14)]),'deb':(20,[(0,14)])}
vu=0
for k in K:
    for t,(n,f) in ty.items():
        for i in range(len(A[k][t])//n):
            if t=='enn' and A[k]['occ'][i]==255==B[k]['occ'][i]: continue
            a,b=A[k][t][i*n:i*n+n],B[k][t][i*n:i*n+n]; d=[(x,y,a[x:y].hex(),b[x:y].hex()) for x,y in f if a[x:y]!=b[x:y]]
            if d: print(k,t,i,d,*(('script',a[30:34].hex(),b[30:34].hex(),'fiche',a[16:20].hex(),b[16:20].hex()) if t=='enn' else ())); vu+=1
    if vu>12: break
