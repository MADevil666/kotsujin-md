"""releve_sat.py REF DEBUT FIN PAS SORTIE : table des sprites reelle (plans actifs : boulettes, explosions, laser), une image sur PAS, chaque entree avec le nom de son image -> pickle, pour simuler des allegements (oracle/options.py)"""
import sys,re,struct,io,contextlib,pickle,os; SANS=os.environ.get('SANS','').split()
nom,A,B,PAS,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; sys.argv=['compare.py',nom,str(B)]
s_=open('compare.py',encoding='utf8').read(); x="m.appel('jeu_image'); m.appel('jeu_anime')"; assert x in s_
d=open('../megadrive/src/sprites_d.c').read(); f=lambda n,p:[tuple(map(int,q)) for q in re.findall(p,d[d.index(n):].split('};')[0])]
V=f('VUES[]',r'\{&PIECES\[(\d+)\],(\d+),(\d+)\}'); K=f('BLOCS[]',r'\{(\d+)UL,(\d+)\}'); j=open('../megadrive/src/jeu_donnees.c').read()
im={int(a):(int(b),c) for a,b,c in re.findall(r'0,(\d+),(?:-?\d+,){6}VUES\+(\d+),[^\n]*/\* ([\w.]+) \*/',j)}; ks=sorted(im); nomb={}
for i,k in enumerate(ks):
    for v in range(im[k][0],im[ks[i+1]][0] if i+1<len(ks) else len(V)): nomb.setdefault(V[v][1]//4,im[k][1])
R=[]; D=[0]; TX,T0,T1=0x320000,0x321000,0x321800; sc=[]
def avant(m,n):
    if n==0: m.u.mem_write(TX,bytes(0x3000)); m.p32('texte',TX); m.p32('corps_t',0x322000); m.u.mem_write(m.sym['bal_t'],struct.pack('>II',T0,T1)); m.p16('bal_tuile',0xC063); m.p16('bal_comp',0xC2BC)
    if n>=A: m.p8('texte_n',0); m.p8('bal_pret',1); m.p16('exp_on',1); m.p16('ray_on',1); m.p16('corps_on',1); m.p16('exp_court',1); [m.p16(v,int(v not in SANS)) for v in ('vol_on','ecl_court')]
def entre(m,n):
    if n>=A: D[0]=m.lire('f1707',1)[0]; m.p8('f1707',D[0]&0x7F)
def apres(m,n):
    if n<A: return
    m.p8('f1707',D[0])
    if n%PAS: return
    satp,=struct.unpack('>I',m.lire('satp',4)); sat,=struct.unpack('>I',m.lire('sat',4)); ns=(satp-sat)//8; q=struct.unpack('>'+'hHHh'*ns,m.u.mem_read(sat,8*ns)) if ns else (); bl=struct.unpack(f'>{2*len(K)}H',m.lire('bl',4*len(K)))
    T=sorted((bl[2*b],K[b][1],b) for b in range(len(K)) if bl[2*b]); import bisect; deb=[t[0] for t in T]; L=[]
    for i in range(ns):
        y,tl,a,xx=q[4*i:4*i+4]; t=a&0x7FF; k=bisect.bisect_right(deb,t)-1; ok=k>=0 and t<T[k][0]+T[k][1]
        L.append((y-140,xx-128,((tl>>10&3)+1)*8,((tl>>8&3)+1)*8,nomb.get(T[k][2],'?') if ok else '?',T[k][2] if ok else -1,t-T[k][0] if ok else 0,a>>11&3))
    R.append((n,m.lire('f1709',1)[0],struct.unpack('>H',m.lire('aff_perdus',2))[0],L))
o=io.StringIO(); Z=s_.replace(x,"AVANT(m,n); m.appel('jeu_image'); ENTRE(m,n); m.appel('jeu_anime'); APRES(m,n)")
with contextlib.redirect_stdout(o):
    try: exec(compile(Z,'c','exec'),{'__name__':'__main__','AVANT':avant,'APRES':apres,'ENTRE':entre})
    except SystemExit: pass
print(nom,o.getvalue().strip().split('\n')[-1][:80],len(R)); pickle.dump(R,open(out,'wb'))
