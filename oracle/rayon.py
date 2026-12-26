"""rayon.py REF DEBUT FIN : double laser du boss 3 (laser.002) regroupe (ray_on, anim_ray). Etat du jeu verifie par compare.py ; image du laser recomposee depuis la table des sprites
et comparee, point par point, a tous ses segments poses un par un ; sprites du laser et table pleine, sans et avec."""
import sys,re,struct,io,contextlib,numpy as np
BLEU=len(sys.argv)>4   # quatrieme argument : le laser bleu du joueur (co2l.*, paire.*), toujours regroupe
nom,A,B=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); sys.argv=['compare.py',nom,str(B)]
S=open('compare.py',encoding='utf8').read(); x="m.appel('jeu_image'); m.appel('jeu_anime')"; assert x in S
d=open('../megadrive/src/sprites_d.c').read(); f=lambda n,p:[tuple(map(int,q)) for q in re.findall(p,d[d.index(n):].split('};')[0])]
P=f('PIECES[]',r'\{(-?\d+),(-?\d+),(-?\d+),(-?\d+),0\}'); V=f('VUES[]',r'\{&PIECES\[(\d+)\],(\d+),(\d+)\}'); K=f('BLOCS[]',r'\{(\d+)UL,(\d+)\}'); T=np.frombuffer(open('../megadrive/src/sprites.bin','rb').read(),np.uint8).reshape(-1,32); T=np.stack([T>>4,T&15],2).reshape(-1,8,8)
j=open('../megadrive/src/jeu_donnees.c').read(); IMB={n:int(re.search(r'VUES\+(\d+),[^\n]*/\* '+re.escape(n)+r' \*/',j)[1]) for n in (['co2l.00%d'%k for k in range(3)]+['paire.%d'%k for k in range(3)] if BLEU else ['laser.002']+['rayon.%d'%k for k in range(1,9)])}
NUM={int(re.search(r'0,(\d+),(?:-?\d+,){6}VUES\+\d+,[^\n]*/\* '+re.escape(n)+r' \*/',j)[1]):b for n,b in IMB.items() if n[0] in 'cl'}
LB={V[b+v][1]//4 for b in IMB.values() for v in range(16)}
def pose(C,y,x_,ta,b,rang,fl):
    l,h=(ta>>2)+1,(ta&3)+1; t=T[K[b][0]//32+rang:][:l*h].reshape(l,h,8,8).transpose(1,2,0,3).reshape(h*8,l*8)
    if fl&1: t=t[:,::-1]
    if fl&2: t=t[::-1]
    Y,X=np.mgrid[y:y+h*8,x_:x_+l*8]; m=(t>0)&(Y>=0)&(Y<200)&(X>=0)&(X<224); C[Y[m],X[m]]=t[m]
def tour(on):
    st=dict(n=0,spr=0,max=0,plein=0,comp=0,manq=0,trop=0,coul=0,tot=0,pire=[],tu=0)
    def avant(m,n): m.p16('ray_on',int(on and n>=A))
    def apres(m,n):
        if n<A: return
        k=m.u16('njrn'); J=struct.unpack(f'>{4*k}H',m.lire('journal',8*k)); s=lambda q:q-65536 if q>32767 else q; L=[(s(J[4*i]),s(J[4*i+1]),J[4*i+3],NUM[J[4*i+2]]) for i in range(k) if J[4*i+2] in NUM]
        if not L: return
        satp,=struct.unpack('>I',m.lire('satp',4)); sat,=struct.unpack('>I',m.lire('sat',4)); ns=(satp-sat)//8; Q=[struct.unpack('>hHHh',m.u.mem_read(sat+8*i,8)) for i in range(ns)]
        bl=struct.unpack(f'>{2*len(K)}H',m.lire('bl',4*len(K))); qui={bl[2*b]+r:(b,r) for b in LB if bl[2*b] for r in range(K[b][1])}
        U=[(q,qui[q[2]&0x7FF]) for q in Q if q[2]&0x7FF in qui]; st['n']+=1; st['spr']+=len(U); st['max']=max(st['max'],len(U)); st['plein']+=ns>=80
        if ns>=80: return
        a=np.zeros((200,224),np.uint8); b=a.copy()
        for q,(bb,r) in reversed(U): pose(a,q[0]-140,q[3]-128,q[1]>>8,bb,r,q[2]>>11&3)
        for X,Y,v,z in reversed(L):
            p,b4,_=V[z+v]; py,pt,px,ta=P[p]; pose(b,py-140+((Y-480)>>6),px-128+((X-480)>>6),ta,b4//4,pt&0x7FF,pt>>11&3)
        mq,tr=int(((b>0)&(a==0)).sum()),int(((a>0)&(b==0)).sum()); st['comp']+=1; st['manq']+=mq; st['trop']+=tr; st['coul']+=int(((a>0)&(b>0)&(a!=b)).sum()); st['tot']+=int((b>0).sum()); st['pire'].append((mq+tr,n,mq,tr)); 
        if mq+tr>=max(p[0] for p in st['pire']): st['im']=(n,a,b)
    o=io.StringIO(); Z=S.replace(x,"AVANT(m,n); "+x+"; APRES(m,n)")
    try:
        with contextlib.redirect_stdout(o): exec(compile(Z,'c','exec'),{'__name__':'__main__','AVANT':avant,'APRES':apres})
    except SystemExit as e:
        if e.code: print(o.getvalue()[-600:]); raise
    print('avec' if on else 'sans','|',o.getvalue().strip().split('\n')[-1][:110]); c=st['comp'] or 1; n=st['n'] or 1
    print(f"  {st['n']} images a laser : {st['spr']/n:.1f} sprites de laser (max {st['max']}), table pleine {100*st['plein']/n:.0f} % ; {st['comp']} comparees : points du laser {st['tot']/c:.0f}, manquants {st['manq']/c:.1f}, en trop {st['trop']/c:.1f}, autre nuance {st['coul']/c:.1f} ; pires (ecart, image, manquants, en trop)",sorted(st['pire'])[-4:]); return st
if __name__=='__main__':
    for on in (1,) if BLEU else (0,1): r=tour(on)
    if 'im' in r:
        from PIL import Image; n,a,b=r['im']; c=np.array([[0,0,0]]+[[40+14*i]*3 for i in range(15)],np.uint8); e=np.zeros((200,224,3),np.uint8); e[(a>0)&(b>0)]=90; e[(b>0)&(a==0)]=(255,60,60); e[(a>0)&(b==0)]=(60,255,60)
        Image.fromarray(np.concatenate([c[b],c[a],e],1)).resize((1344,400),0).save('../megadrive/test/res/rayon.png'); print('pire image',n)
