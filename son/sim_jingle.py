"""sim_jingle.py AVANT MORCEAU BRUIT ATTENTE PHASE : vraie sequence de son.c autour du lancement d'un morceau"""
import sys,os; sys.dont_write_bytecode=True; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sim_z80 as S
S.commande.C=0x100; S.commande.P=0x104; TR=3579545/59.92
def essai(avant,k,bruit,att,phase,tenu=5500,duree=1.0,code=None,rom=None):
    rom=rom or open(S.M+'kotsujin.bin','rb').read(); z=S.Z(code or S.pilote(),rom,att); BR,DEB=S.bruits(); z.va(z,TR) if 0 else S.Z.va(z,TR)
    F=0x1D00; z.m[F+0x80]=z.m[F+0x81]=0; q=dict(b=None,neuf=0,ecr=0); RIEN=bytes([2,0xDF,0xFF,0xFF]); n=0
    def trame():
        if q['b'] is None: return
        p,i=q['b']; lu=z.m[F+0x80]
        if q['neuf']: q['neuf']=0; q['ecr']=lu
        while ((q['ecr']-lu)&0x7F)<32:
            c=p[i]
            if c==0xFF: q['b']=None; break
            z.m[F+q['ecr']:F+q['ecr']+c+1]=p[i:i+c+1]; i+=c+1; q['ecr']=(q['ecr']+8)&0x7F
        z.m[F+0x81]=q['ecr']
        if q['b'] is not None: q['b']=(p,i)
    def commande(f):
        while z.m[0x160]&1: z.pas()
        z.t+=60; f()
    t0=None; T=z.t; j=int(.9*60)
    S.commande(z,rom,avant); fin=j+int(duree*60)
    for n in range(fin):
        T+=TR; ev=[]
        if n==j-6 and bruit: q.update(b=(BR,DEB[bruit]),neuf=1)
        if n==j:
            z.va(T-TR+tenu+phase*(TR-tenu)); t0=z.t; q.update(b=(RIEN,0),neuf=1)
            commande(lambda:z.m.__setitem__(slice(0x10C,0x10D),b'\0') or z.m.__setitem__(0x100,z.m[0x100]|0x40)); commande(lambda:z.m.__setitem__(0x10D,0) or z.m.__setitem__(0x100,z.m[0x100]|0x80)); commande(lambda:S.commande(z,rom,k))
        z.va(T); z.irq=1; z.t+=tenu; trame(); a=z.t; z.va(a+30)
        if z.t<a+230: z.va(a+230)
        z.irq=0 if z.t-T>tenu else z.irq
    return z,t0
def analyse(z,t0):
    # PSG
    vol=[15]*4; l=0; H=[]; 
    for t,g,p,v,pc in z.log:
        if g!='p': continue
        if v&0x90==0x90: vol[v>>5&3]=v&15; H.append(((t-t0)/3579.545,tuple(vol)))
        l=v
    # delais YM : 17 horloges adresse->donnee, 83 (ou 47 a partir de A0) donnee->suite ; 2,14 horloges par cycle Z80
    serre={}; pt=pg=None; pr=0
    for t,g,p,v,pc in z.log:
        if g=='p': continue
        if pg is not None:
            d=(t-pt)*15/7; m=17 if pg=='a' else 47 if pr>=0xA0 else 83 if pr!=0x2A else 0
            if d<m: k=(pg,hex(pr),hex(pc)); serre.setdefault(k,[]).append((round(d),t-t0))
        if g=='a': pr=v
        pt,pg=t,g
    return H,serre
if __name__=='__main__':
    a=sys.argv; z,t0=essai(int(a[1]),int(a[2]),int(a[3]),float(a[4]),float(a[5])); H,s=analyse(z,t0)
    x=[(round(t,1),v) for t,v in H if t<0][-1:]; print('avant',x,'apres',[(round(t,1),v) for t,v in H if 0<=t][:14],'lectures rom',z.lu)
    K=[(round((t-t0)/3579.545,1),p,v) for (t,g,p,v,pc),o in zip(z.log[1:],z.log) if g=='d' and o[1]=='a' and o[3]==0x28 and t>t0]; print('notes',[(t,hex(v)) for t,p,v in K][:14])
    for k,v in sorted(s.items(),key=lambda k:-len(k[1]))[:12]: print('trop serre',k,len(v),'fois, min',min(v)[0],'horloges')
