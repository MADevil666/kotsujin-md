"""musique.py : partitions relevees sur le vrai pilote NAX (relever.py, version 86) -> megadrive/src/musiques.bin (paquet XGM2 a 15 pistes, numeros du jeu) et son/pistes.json.
Un battement de NAX (timer A) = une image du pilote XGM2 modifie (timer B). FM 1 a 6 telles quelles (aucun echantillon : la voie 6 reste en FM), SSG 1-2 -> PSG 1-2.
SSG 3 : bruitages dans les niveaux (bruits.py) ; musique seulement dans les morceaux 0, 9 et 11, ou le jeu ne fait aucun bruit."""
import sys,os,json; sys.dont_write_bytecode=True
import numpy as np,struct; import xgm2
D=os.path.dirname(os.path.abspath(__file__)); V='fm' if 'fm' in sys.argv[1:] else ''; SORTIE=D+('/musiques_fm.bin' if V else '/../megadrive/src/musiques.bin')   # fm : l'autre version du jeu (FM MODE MONO : 3 FM + 3 SSG), journaux/fmK.npz
FS98,FSMD=7987200/144,7670454/144; PSGR=3579545/32/(7987200/64)   # periode PSG pour une periode SSG de 1
PSGA=1.5                                     # pas de 2 dB retires au PSG : 3 dB sous l'original face a la FM, reglage retenu par l'utilisateur sur WonderMega pour MDT5
VOIES=(0,1,2,4,5,6)
DOUX=int(os.environ.get('DOUX','0'))
def frequence(v): oc=v>>11&7; x=int(round((v&2047)*FS98/FSMD)); return (oc<<11|x) if x<2048 else (min(7,oc+1)<<11|x>>1)
def vol(v,plus=PSGA): return 15 if v==0 else min(15,int((15-v)*1.5+plus+.5))
def lire(k):
    """-> evenements par battement [(genre,voie,valeur)], duree du battement, debut de boucle, longueur"""
    z=np.load(D+'/journaux/%s%02d.npz'%(V,k)); n=max(int(z['n'])+1,4000); dt=144*(1024-int(z['ta'][-1]))/7987200; R=[0]*512; ev=[[] for _ in range(n)]; on=[False]*6; sal=set(); ssg=[None]*3
    for i in range(6): R[(256 if i>2 else 0)+0xB4+i%3]=0xC0
    def fm(c):
        p=256 if c>2 else 0; i=c%3
        return (tuple(R[p+r+i+4*o] for r in(0x30,0x50,0x60,0x70,0x80) for o in range(4))+(R[p+0xB0+i]&63,(R[p+0xB4+i]&0xF7) or 0xC0),tuple(R[p+0x40+i+4*o]&127 for o in range(4)),frequence(R[p+0xA4+i]<<8|R[p+0xA0+i]),
                tuple(frequence(R[0xAC+j]<<8|R[0xA8+j]) for j in range(3)) if c==2 and R[0x27]>>6==1 else None)      # mode special de la voie 3 : une hauteur par operateur (jingle de la version fm)
    def clore(b):
        for c in sal:
            if on[c]: ev[b].append(('etat',c,fm(c)))
        sal.clear()
        for c in range(3):
            e=(R[8+c]&15,R[2*c]|(R[2*c+1]&15)<<8)
            if e!=ssg[c]: ssg[c]=e; ev[b].append(('ssg',c,e))
    der=0
    for b,q,v in z['a'].tolist():
        b=max(b,0)
        if b!=der: clore(der); der=b
        if q==0x28:
            c=(v&3)+(3 if v&4 else 0)
            if v>>4: ev[b].append(('on',c,fm(c))); on[c]=True; sal.discard(c)
            elif on[c]:
                if c in sal: ev[b].append(('etat',c,fm(c))); sal.discard(c)
                ev[b].append(('off',c,None)); on[c]=False
        else:
            R[q]=v
            if q&255>=0x30 and q&0xFC!=0xA4: sal.add(2 if 0xA8<=q<=0xAE else (3 if q>255 else 0)+(q&3))
    clore(der)
    # boucle : plus petite periode des notes FM sur la fin du releve ; volumes non compares (morceau 5 : une voie perd 3 dB a chaque tour dans l'original, le premier tour est garde)
    H=np.array([hash(tuple((c,v[2],v[0][20]) for g,c,v in e if g=='on')) if any(g=='on' for g,_,_ in e) else 0 for e in ev]); J=np.nonzero(H)[0]
    if not len(J): return ev[:400],dt,200,200
    if J[-1]>n-1500:
        F=J[(J>n//2)]
        for P in range(200,n//2-1600):
            j=F[F<n-P-1]
            if len(j)<8 or (H[j[-8:]]!=H[j[-8:]+P]).any() or (H[n//2:n-P-1]!=H[n//2+P:n-1]).any(): continue
            d=np.nonzero(H[:n-P-1]!=H[P:n-1])[0]; s=int(d[-1])+1 if len(d) else 0
            return ev,dt,s,P                             # tout le releve : recale y choisit la boucle
        raise SystemExit('%d : boucle introuvable'%k)
    T=int(J[-1])+int(6/dt); q=int(.5/dt); return ev[:T],dt,T-q,q
def recale(ev,dt,deb,L):
    """la boucle est reculee jusqu'a un battement ou toutes les notes enfoncees sont les memes (instrument, volume, hauteur) a la fin du premier passage et a la fin de la boucle.
    Sans cela il fallait couper ou figer les notes tenues au point de boucle, deja au premier passage (glissement grave du morceau 2 perdu a 1 s)"""
    E=[]; st=[(False,None)]*6
    for x in ev:
        E.append(tuple(st))
        for g,c,v in x:
            if g=='on': st[c]=(True,v)
            elif g=='off': st[c]=(False,None)
            elif g=='etat' and st[c][0]: st[c]=(True,v)
    fin=min(L,len(ev)-deb-L); sans=lambda e:tuple((a,v and (v[0],v[2])) for a,v in e)
    for s in range(fin):
        if E[deb+s]==E[deb+L+s]: return ev[:deb+L+s],dt,deb+s,L
    for s in range(fin):   # morceaux 5 et 8 : une voie perd 3 dB a chaque tour dans l'original ; volume du premier tour repris a la boucle
        if sans(E[deb+s])==sans(E[deb+L+s]):
            ev=ev[:deb+L+s]; ev[deb+s]=[('etat',c,v) for c,(a,v) in enumerate(E[deb+s]) if a]+ev[deb+s]; return ev,dt,deb+s,L
    if len(ev)==deb+L: return ev,dt,deb,L   # silence a la fin
    raise SystemExit('notes tenues jamais les memes a la boucle')
def convertir(k,muet=()):
    ev,dt,deb,L=recale(*lire(k)); T=deb+L; trois=k in(0,9,11); F=[]; P=[]; tb=[]; err=0.; x=dt*FSMD*144/2304
    for t in range(T): n=int(round(x-err)); err+=n-x; tb.append(256-n)          # le timer B va par pas de 0,3 ms : l'ecart ne depasse jamais un demi-pas
    spec=False; st={c:dict(spe=None,inst=None,tl=None,on=False,f=None) for c in range(6)}; pv=[15]*3; tn=[None]*3; bas=0; notes=0
    ssgt=[[] for _ in range(3)]
    for t in range(T):
        for g,c,v in ev[t]:
            if g=='ssg' and v[0] and (not ssgt[c] or ssgt[c][-1]!=v[1]): ssgt[c].append(v[1])
    for t in range(T):
        o=bytearray(); g=bytearray()
        if t==0:
            o+=b'\xfd\xfb'                                 # convertisseur coupe : la voie 6 joue en FM
            for c in range(4): g+=bytes([0x8F|c<<4])
        if t==deb:
            for q in st.values(): q['inst']=q['f']=q['spe']=None              # tout est reecrit au premier evenement de chaque voie
            for c in range(3 if trois else 2):
                if tn[c] is not None: g+=bytes([0x20|c<<2|tn[c]>>8,tn[c]&255])
                g+=bytes([0x80|c<<4|pv[c]])
        n=t+1 if t+1<T else deb
        if t==0 or t==deb or tb[n]!=tb[t]: o+=bytes([0xF9,tb[n]])
        for G,p,v in ev[t]:
            if G=='ssg':
                if p==2 and not trois or 'P' in muet: continue
                a,d=v; w=vol(a); d=d*PSGR
                if d>1023.5 and w<15: bas+=1
                while d>1023.5: d/=2                             # sous 109 Hz : a l'octave
                d=max(1,int(round(d)))
                if w<15 and d!=tn[p]: tn[p]=d; g+=bytes([0x20|p<<2|d>>8,d&255])
                if w!=pv[p]: pv[p]=w; g+=bytes([0x80|p<<4|w])
                continue
            if 'F%d'%p in muet or 'F' in muet: continue
            c=VOIES[p]; q=st[p]
            if G=='off':
                if q['on']: o+=bytes([0x40|c]); q['on']=False
                continue
            # note deja enfoncee : NAX reecrit la touche a chaque battement d'un glissement, sans la relacher (sans effet sur la puce). Ne PAS relacher ici : la note repartait a chaque battement, bourdonnement a 139 Hz au debut du jingle
            e,tl,f,sp=v
            if p==2 and bool(sp)!=spec: spec=bool(sp); o+=b'\xfa' if spec else b'\xfb'
            if sp and sp!=q['spe']:
                for i in range(3): o+=bytes([0x38|i])+struct.pack('>H',sp[i])
            q['spe']=sp
            if k==11 and DOUX and tuple(e[0:4])==(0x0F,0x09,0x25,0x01): tl=(tl[0],tl[1],min(127,tl[2]+DOUX),tl[3])   # essai : grain du premier son du jingle attenue (porteuse S2, modulee par S1 en retroaction 7) ; DOUX=0 : comme l'original
            if q['inst']!=e: o+=bytes([0x20|c])+bytes(e[0:4])+bytes(tl)+bytes(e[4:20])+bytes(4)+bytes([e[20],e[21]]); q['inst']=e
            elif tl!=q['tl']:
                for i in range(4):
                    if tl[i]!=q['tl'][i]: o+=bytes([0x90|i<<2|c&3,tl[i]<<1|c>>2])
            q['tl']=tl
            if G=='on': o+=bytes([0x30|c])+struct.pack('>H',f|0x8000); q['on']=True; notes+=1
            elif f!=q['f']: o+=bytes([0x30|c])+struct.pack('>H',f)
            q['f']=f
        F.append(bytes(o)); P.append(bytes(g))
    lache=[]                                            # rien a relacher : boucles exactes (recale) ; morceaux qui finissent : l'original garde ses touches enfoncees
    return F,P,deb,dict(k=k,tick=dt,debut=deb*dt,boucle=L*dt,battements=T,notes=notes,psg_bas=bas,relachees=lache,max=max(map(len,F)),moyen=sum(map(len,F))/T/dt)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(8) as e: R=list(e.map(convertir,range(15)))
    for *_,i in R: print('%2d : battement %.2f ms, %.1f s + boucle %.1f s, %d notes FM, PSG sous 109 Hz %d, relachees %s, %d octets au plus, %.0f octets/s'%(i['k'],i['tick']*1000,i['debut'],i['boucle'],i['notes'],i['psg_bas'],i['relachees'],i['max'],i['moyen']))
    b,deb,t=xgm2.paquets([([(F,P,d) for F,P,d,_ in R],[])],[]); open(SORTIE,'wb').write(b); json.dump([i for *_,i in R],open(D+'/pistes%s.json'%('_fm' if V else ''),'w'),indent=1); print(len(b)//1024,'Ko ;',t)
