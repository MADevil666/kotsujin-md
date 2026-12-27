import numpy as np
D={m:np.load(f'test/res/son_{m}.npz') for m in('cd','sans')}; e=[]
A,B=(D[m]['T'] for m in('cd','sans')); fin=int(min(A[:,0].max(),B[:,0].max()))
for X in(A,B): e.append(np.array([X[(X[:,0]>=i)&(X[:,0]<i+5),2].mean() for i in range(10,fin-5,5)]))
print('images',fin,'moyennes',e[0].mean(),e[1].mean(),'correlation du niveau',np.corrcoef(*e)[0,1])
S=[]
for m in('cd','sans'):
    p=D[m]['pcm'][::2].astype(float); n=4096; k=len(p)//n; F=np.abs(np.fft.rfft(p[:k*n].reshape(k,n)*np.hanning(n),axis=1)); S.append(np.log(F.mean(0)[:1500]+1))
print('correlation des spectres moyens',np.corrcoef(*S)[0,1])
