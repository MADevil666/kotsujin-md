"""python son/compare.py K ... : enregistrement megadrive/test/res/son/(256+K).wav contre le PC-98 : niveaux FM et PSG, calage au debut et a la fin (tempo)"""
import sys; from rend98 import *; from scipy.signal import stft; from scipy.optimize import nnls; from concurrent.futures import ProcessPoolExecutor
H=441; N=2048; ED=np.geomspace(55,6500,48)
def bd(x): f,_,Z=stft(x,44100,nperseg=N,noverlap=N-H); P=abs(Z)**2; return np.array([P[(f>=a)&(f<max(b,a+22))].sum(0) for a,b in zip(ED,ED[1:])])
def cale(X,T):                                    # position de T dans X, en centiemes
    a=np.log(X+1e2); b=np.log(T+1e2); a=a-a.mean(1,keepdims=True); b=b-b.mean(1,keepdims=True); L=a.shape[1]+b.shape[1]
    s=np.fft.irfft((np.fft.rfft(a,L)*np.conj(np.fft.rfft(b,L))).sum(0),L)[:max(1,a.shape[1]-b.shape[1])]; return int(np.argmax(s))
def un(k):
    x=load(GEN+'/../megadrive/test/res/son/%d.wav'%(256+k)); sec=min(int(len(x)/44100)-4,60); R=[bd(ref(k,sec,z)) for z in('fm','ssg')]; X=bd(x); T=sum(R); m=min(1200,T.shape[1]//2); d=cale(X,T[:,:m])
    q=T.shape[1]-m-10; lo=max(0,d+q-300); e=cale(X[:,lo:lo+m+600],T[:,q:q+m])+lo-d-q
    n=min(X.shape[1]-d,T.shape[1])-20; X=X[:,d:d+n]; R=[r[:,:n] for r in R]; k9=np.ones(9)/9; li=lambda z:np.apply_along_axis(lambda v:np.convolve(v,k9,'same'),1,z)[:,::5]; X=li(X); R=[li(r) for r in R]
    w=1/(X+.02*X.mean())
    for i in range(12): M=np.stack([(r*w).ravel() for r in R],1); g,_=nnls(M,(X*w).ravel()); w=1/(sum(c*r for c,r in zip(g,R))+.02*X.mean())
    g=10*np.log10(g+1e-9); f=lambda z:np.log(z+1e-3*z.mean()).ravel(); return '%2d | calage %.2f s, ecart en fin de %d s %+.2f s | FM %+.1f PSG %+.1f dB, PSG face a la FM %+.1f | ressemblance %.2f | crete %.0f %%'%(k,d/100,sec,e/100,g[0],g[1],g[1]-g[0],np.corrcoef(f(X),f(sum(R)))[0,1],abs(x).max()/327.67)
if __name__=='__main__':
    with ProcessPoolExecutor(5) as e:
        for r in e.map(un,map(int,sys.argv[1:])): print(r,flush=True)
