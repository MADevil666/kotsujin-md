"""python son/compare_bruits.py : bruitages enregistres (512+n).wav contre le PC-98 : energie, duree, centre du spectre ; reference de niveau : la FM (-3,1 dB dans BizHawk, mesure de compare.py)"""
import sys; from rend98 import *; FM=10**(-3.1/20)
def mes(y):
    e=np.array([(y[i:i+441]**2).mean() for i in range(0,len(y)-441,441)]); v=np.nonzero(e>e.max()*1e-3)[0]; y=y[v[0]*441:(v[-1]+1)*441]; P=abs(np.fft.rfft(y*1.))**2; f=np.fft.rfftfreq(len(y),1/44100); ok=(f>40)&(f<16000); P=P[ok]; f=f[ok]
    return 10*np.log10(e.sum()*441),10*np.log10(e.max()),(v[-1]-v[0]+1)*10,np.exp((np.log(f)*P).sum()/P.sum()),v[0]
T6=144*(1024-511)/7987200                       # battement du morceau 6 (silence), joue pendant l enregistrement ; NAX avance aussi les bruitages a chaque battement
for n in range(1,27):
    x=load(GEN+'/../megadrive/test/res/son/%d.wav'%(512+n)); x=sosfilt(HP,x-np.median(x)); e=np.array([abs(x[i:i+441]).max() for i in range(0,len(x)-441,441)]); t=np.nonzero(e>e[60:].max()*.03)[0]; t=t[t>100]
    if not len(t): print(n,'MUET'); continue
    a=mes(x[(t[0]-2)*441:][:int(1.85*44100)]); r=bruit98(n,1.85,T6); r=mes(r*FM); print('%2d | energie %+5.1f dB, crete %+5.1f dB | duree %4d ms (PC-98 %4d) | centre %5.0f Hz (PC-98 %5.0f)'%(n,a[0]-r[0],a[1]-r[1],a[2],r[2],a[3],r[3]))
