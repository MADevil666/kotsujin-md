"""rend98.py : rendus de reference du PC-98 (journaux du vrai NAX) : FM par Nuked (rendu/vgm.exe), SSG calcule. 44100 Hz mono. Adapte de reference/rend.py.
ref(k,secondes,'fm'|'ssg') ; bruit98(n,secondes) : bruitage n seul (SSG 3 : son et bruit)"""
import subprocess,wave,numpy as np,os,sys,struct,json
sys.dont_write_bytecode=True; GEN=os.path.dirname(os.path.abspath(__file__)); W=GEN+'/../megadrive/test/res/ref'; os.makedirs(W,exist_ok=True); FNR=(7987200/144)/(7670454/144)
def load(f):
    w=wave.open(f); return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,w.getnchannels()).astype(float).mean(1)
def journal(k): z=np.load(GEN+'/journaux/%02d.npz'%k); dt=144*(1024-int(z['ta'][-1]))/7987200; return [(max(b,0)*dt,r,v) for b,r,v in z['a'].tolist()]
def vgm(ec,secs,o):
    out=bytearray(); f=0
    for t,r,v in ec:
        if t>secs: break
        while f<int(t*60): out+=b'\x62'; f+=1
        out+=bytes([0x53 if r>255 else 0x52,r&255,v])
    out+=b'\x62'*(int(secs*60)-f+60)+b'\x66'; h=bytearray(0x80); h[:4]=b'Vgm '; P=lambda a,v:struct.pack_into('<I',h,a,v); P(8,0x160); P(4,0x80+len(out)-4); P(0xC,3579545); P(0x1C,0x64); P(0x2C,7670454); P(0x34,0x4C)
    open(o+'.vgm','wb').write(h+out); subprocess.run([GEN+'/rendu/vgm.exe',o+'.vgm',o,str(secs),'0x1f'],check=True,capture_output=True); os.remove(o+'.vgm'); x=load(o); os.remove(o); return x-np.median(x[:200])
def sinus():
    e=[(0,0xB4,0xC0),(0,0xB0,7),(0,0xA4,0x22),(0,0xA0,0x69)]+[(0,r+4*k,v) for k in range(4) for r,v in((0x30,1),(0x40,0 if k==0 else 127),(0x50,31),(0x60,0),(0x70,0),(0x80,15))]+[(0,0x28,0xF0)]
    return vgm(e,1,W+'/sinus%d.wav'%os.getpid())[8000:40000].std()
S0=sinus(); A=S0*10**(-8.8/20)                     # amplitude d'une voie SSG a fond, face au sinus FM a fond (meme rapport que MDT4)
def ref(k,secs,quoi):
    J=journal(k); n=int(secs*44100)
    if quoi=='fm':
        ec=[(0,r,0xC0) for r in(0xB4,0xB5,0xB6,0x1B4,0x1B5,0x1B6)]; hi={}
        for t,r,v in J:
            if r==0x28: ec.append((t,r,v)); continue
            if r&255<0x30: continue
            q=r&0xFC
            if q in(0xA4,0xAC): hi[r]=v; continue
            if q in(0xA0,0xA8):
                h=hi.get(r+4,0); oc=h>>3&7; f=round(((h&7)<<8|v)*FNR)
                if f>2047: f>>=1; oc=min(7,oc+1)
                ec+=[(t,r+4,oc<<3|f>>8),(t,r,f&255)]; continue
            ec.append((t,r,v&0xF7 if q==0xB4 else v))
        return vgm(ec,secs,W+'/r%d_%d.wav'%(k,os.getpid()))[:n]
    x=np.zeros(n); R=[0]*16; R[7]=0x38; cur=0.; ph=[0.]*3
    def tranche(a,b):
        a,b=int(a*44100),min(n,int(b*44100))
        if b<=a: return
        for c in range(3):
            d=R[2*c]|(R[2*c+1]&15)<<8; v=R[8+c]&15; f=1996800/16/max(d,1)/44100; p=ph[c]+f*np.arange(b-a); ph[c]=(ph[c]+f*(b-a))%1
            if v and not R[7]>>c&1 and f<.5: x[a:b]+=np.where(p%1<.5,1,-1)*A*10**(-3*(15-v)/20)
    for t,r,v in J:
        if t>cur: tranche(cur,t); cur=t
        if t>secs: break
        if r<16: R[r]=v
    tranche(cur,secs); return x
from scipy.signal import butter,sosfilt
HP=butter(2,30,"high",fs=44100,output="sos")
def bruit98(num,secs,TICK=144*(1024-654)/7987200):
    """suite relevee -> SSG 3 : 8 echantillons calcules par echantillon rendu, produit logique du son et du bruit"""
    o=json.load(open(GEN+'/bruits.json'))[num-1]; S=8; fs=44100*S; N=int(secs*fs); y=np.zeros(N); L=np.empty(1<<17,np.int8); r=1
    for i in range(1<<17): L[i]=r&1; r=r>>1|((r^r>>3)&1)<<16
    pt=pn=0.; t0=0
    for t,(p,s,n,b,v,pe,f) in enumerate(o):
        a,z=int(t*TICK*fs),min(N,int((t+1)*TICK*fs)); k=np.arange(max(0,z-a))
        if f>=0: t0=t
        if v&16: v=max(0,15-(t-t0)*TICK/(16*16*pe/1996800))
        qs=pt+k*(124800/max(p,1)/fs); qn=pn+k*(124800/max(n,1)/fs); pt+=(z-a)*(124800/max(p,1)/fs); pn+=(z-a)*(124800/max(n,1)/fs)
        if v<=0 or not(s or b): continue
        g=np.ones(len(k)); 
        if s: g=g*(qs%1<.5)
        if b: g=g*L[qn.astype(np.int64)&0x1FFFF]
        y[a:a+len(k)]=(2*g-1)*A*10**(-3*(15-v)/20)
    return sosfilt(HP,y[:len(y)//S*S].reshape(-1,S).mean(1))
