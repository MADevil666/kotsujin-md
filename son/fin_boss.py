# ana.py N trame_fin : autour du debut du jingle dans la vraie fin de niveau, niveau et aigus par 20 ms, contre le jingle seul (267.wav)
import wave,numpy as np,sys
from numpy.fft import rfft,irfft
def lit(p):
    d=open(p,'rb').read(); i=d.index(b'data')+8; d=d[i:len(d)-(len(d)-i)%4]; return np.frombuffer(d,np.int16).reshape(-1,2).astype(float).mean(1)
f=44100; r=lit(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../megadrive/test/res/son/267.wav'); r[:f]=0; i0=int(np.argmax(abs(r)>60)); n=int(f*.02); hp=lambda a:np.diff(a,2)
env=lambda a:[int(np.sqrt((a[i:i+n]**2).mean())) for i in range(0,len(a)-n,n)]
W,N,T=sys.argv[1],sys.argv[2],int(sys.argv[3]); a=lit(W+'/bs'+N+'.wav'); o=max(0,int((T/59.92-4)*f)); a=a[o:o+int(14*f)]
K=r[i0+int(1.5*f):i0+int(4*f)]; M=len(a)+len(K); cc=irfft(rfft(a,M)*np.conj(rfft(K,M)),M)[:len(a)]; s=int(np.argmax(cc))-int(1.5*f)
print('bs'+N,'jingle a trame %.1f, attendu %d ; ressemblance %.2f'%((o+s)/f*59.92,T,cc.max()/np.sqrt((K**2).sum()*(a[s+int(1.5*f):][:len(K)]**2).sum())))
print(' seul   niveau',env(r[i0-3*n:i0+30*n])); print(' seul   aigus ',env(hp(r[i0-3*n:i0+30*n])))
print(' vrai   niveau',env(a[s-25*n:s]),'|',env(a[s-3*n:s+30*n])); print(' vrai   aigus ',env(hp(a[s-25*n:s])),'|',env(hp(a[s-3*n:s+30*n])))
