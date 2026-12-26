"""options.py RELEVE.pkl... : que gagnerait-on, images avec une perte et surface perdue, en sortant des sprites tel ou tel objet, ou en resserrant leur decoupe (releves de releve_sat.py)"""
import sys,re,pickle,collections,numpy as np
d=open('../megadrive/src/sprites_d.c').read(); K=[tuple(map(int,q)) for q in re.findall(r'\{(\d+)UL,(\d+)\}',d[d.index('BLOCS[]'):].split('};')[0])]
T=np.frombuffer(open('../megadrive/src/sprites.bin','rb').read(),np.uint32).reshape(-1,8); plein=(T!=0).any(1); BD={}
def bandes(b,r,w,h,fl):   # pour chaque bande de 8 lignes : premiere et derniere colonne de tuiles non vide
    k=(b,r,w,h,fl&3)
    if k not in BD:
        g=plein[K[b][0]//32+r:][:(w//8)*(h//8)].reshape(w//8,h//8).T; g=g[:,::-1] if fl&1 else g; g=g[::-1] if fl&2 else g; BD[k]=[(int(np.argmax(l)),len(l)-int(np.argmax(l[::-1]))) if l.any() else (0,0) for l in g]
    return BD[k]
def mes(R,sans=lambda n,q:False,serre=False,qui=None):
    im=perte=tab=0
    for n,f,p,L in R:
        W=np.zeros(264,int); N=np.zeros(264,int); per=0; c=0
        for q in L:
            y,x,w,h,nm,b,r,fl=q
            if sans(n,q): continue
            c+=1
            for i,(a,z) in enumerate(bandes(b,r,w,h,fl) if serre and b>=0 else [(0,w//8)]*(h//8)):
                y0=max(y+8*i,0); y1=min(y+8*i+8,200)
                if y1<=y0 or z<=a: continue
                l=8*(z-a); m=(W[y0:y1]+l>320)|(N[y0:y1]>=20); k=int(m.sum())*l
                if k:
                    per+=k
                    if qui is not None: qui[nm]+=k
                W[y0:y1]+=l; N[y0:y1]+=1
        im+=per>0; perte+=per/1024; tab+=c>=80
    n=len(R) or 1; return 100*im/n,perte/n,100*tab/n
def fixes(R):   # objets de 24 points ou plus restes a la meme place d'un releve a l'autre
    S={}
    for (n0,_,_,a),(n1,_,_,b) in zip(R,R[1:]):
        A=collections.Counter((q[0],q[1],q[4]) for q in a if q[2]*q[3]>=512); 
        for q in b:
            if A.get((q[0],q[1],q[4])): S.setdefault(n1,set()).add((q[0],q[1],q[4]))
    return S
if __name__=='__main__':
    for p in sys.argv[1:]:
        R0=pickle.load(open(p,'rb')); print('==',p.split('sat_')[-1][:-4])
        for tit,R in (('hors boss',[r for r in R0 if not r[1]]),('boss',[r for r in R0 if r[1]])):
            if len(R)<20: continue
            qui=collections.Counter(); b=mes(R,qui=qui); ch=collections.Counter(); F=fixes(R)
            for n,f,pp,L in R:
                W=np.zeros(264,int)
                for q in L: W[max(q[0],0):max(q[0]+q[3],0)]+=q[2]
                for q in L:
                    if (W[max(q[0],0):min(q[0]+q[3],200)]>320).any(): ch[q[4]]+=q[2]*q[3]/1024
            top=[k for k,_ in ch.most_common(5)]; f=lambda t,v:print(f'   {t:34s} image avec perte {v[0]:5.1f} %  surface {v[1]:.3f}  table pleine {v[2]:.0f} %')
            print(f' {tit} : {len(R)} images relevees'); f('actuel',b); f('objets immobiles au plan',mes(R,lambda n,q:(q[0],q[1],q[4]) in F.get(n,()))); f('decoupe parfaite (borne)',mes(R,serre=True)); f('sans explosions baku',mes(R,lambda n,q:q[4].startswith('baku')))
            for k in top: f('sans '+k,mes(R,lambda n,q,k=k:q[4]==k))
            print('   charge des lignes pleines :',[(k,round(v/len(R),2)) for k,v in ch.most_common(10)]); print('   ce qui est perdu :',[(k,round(v/1024/len(R),3)) for k,v in qui.most_common(8)])
