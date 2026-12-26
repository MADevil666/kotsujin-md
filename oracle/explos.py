"""explos.py REF DEBUT FIN [LOURDE] : partie avec et sans les grosses explosions au plan A (exp_on). Verifie l'etat du jeu (compare.py), les cases (tuiles du bon bloc, dans l'aire,
sans chevauchement, en tete de page), qu'aucune explosion n'est montree deux fois ; compte les lignes pleines et les tables pleines dans les sprites reellement poses."""
import sys,struct,io,contextlib,re,numpy as np
nom,A,B=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); sys.argv=['compare.py',nom,str(B)]
S=open('compare.py',encoding='utf8').read(); x="m.appel('jeu_image'); m.appel('jeu_anime')"; assert x in S
T=open('../megadrive/src/explos.c').read(); CC=[int(v,16) for v in re.search(r'C\[\]=\{(.*?)\}',T)[1].split(',')]; EV=[tuple(map(int,v)) for v in re.findall(r'\{C\+(\d+),(\d+),(\d+),(-?\d+),(-?\d+)\}',T)]; EI=[tuple(map(int,v.split(','))) for v in re.findall(r'\{(-?\d+(?:,-?\d+){6})\}',T)]
G=lambda q:q-65536 if q>32767 else q
def tour(on):
    st=dict(img=0,pleine=0,table=0,plan=0,cases=0,maxcases=0,faux=0,double=0,perdus=0,entrees=0,exp=0); av=[set()]; EX=[]
    def avant(m,n):
        m.p16('exp_on',int(on and n>=A))
        if n>=A: m.p8('texte_n',0)   # c'est main.c qui le decompte
    def apres(m,n):
        if n<A: return
        st['img']+=1; satp=m.u32('satp') if hasattr(m,'u32') else struct.unpack('>I',m.lire('satp',4))[0]; sat=struct.unpack('>I',m.lire('sat',4))[0]; ns=(satp-sat)//8; d=bytes(m.u.mem_read(sat,8*ns)) if ns else b''
        W=np.zeros(260,int); N=np.zeros(260,int); at=[]
        for i in range(ns):
            y,tl,a,xx=struct.unpack('>hHHh',d[8*i:8*i+8]); w,h=((tl>>10&3)+1)*8,((tl>>8&3)+1)*8; y0=max(y-140,0); W[y0:max(y-140+h,0)]+=w; N[y0:max(y-140+h,0)]+=1; at.append((a,xx,w))
        st['pleine']+=int(W[:200].max()>320 or N[:200].max()>20); st['table']+=int(ns>=80)
        if not on: return
        en=m.u16('exp_n'); cur=set(); vu={}; k=0; et=struct.unpack('>I',m.lire('etocp',4))[0]; ok=True
        for i in range(en):
            e,o=struct.unpack('>II',m.lire('exp_l',8,8*i)); q=bytes(m.u.mem_read(e,56)); X,Y=struct.unpack('>hh',q[:4]); vue=q[5]; im,=struct.unpack('>H',q[14:16]); p,=struct.unpack('>I',m.lire('pat',4,(im&0xFFFE)*2)); num=(p-m.sym['IM'])//58; pre,nv,mx,*bx=EI[num-86]; c0,b4,nc,ox,oy=EV[pre+min(vue,nv)]
            cur.add(e); ax,ay=struct.unpack('>hh',m.lire('IM',4,58*num+18)); tu,=struct.unpack('>H',m.u.mem_read(m.sym['bl']+b4,2))
            if not tu: continue
            cx=(((X-ax)>>6)+4+ox)>>3; cy=(((Y-ay)>>6)+4+oy)>>3
            for c in CC[c0:c0+nc]:
                h,t=struct.unpack('>HH',m.u.mem_read(et+4*k,4)); k+=1; vh=0x4000+(cy<<6)+cx*2+(c>>16); r=(vh-0x4000)//2
                if h!=vh or t!=0xC000+tu+(c&0xFFFF) or r in vu or not (0<=r%32<28 and 0<=r//32<25): ok=False; EX.append((n,num,hex(h),hex(vh),hex(t)))
                vu[r]=1
        if en and any(a&0x8000 and xx+w>352 for a,xx,w in at): ok=False; EX.append((n,'devant le panneau'))
        if not en and any(a&0x8000 for a,_,_ in at): ok=False; EX.append((n,'priorite sans explosion'))
        st['faux']+=int(not ok); st['plan']+=en; st['exp']+=int(en>0); st['cases']+=k; st['maxcases']=max(k,st['maxcases']); st['entrees']+=len(cur-av[0]); av[0]=cur
    o=io.StringIO(); Z=S.replace(x,"AVANT(m,n); "+x+"; APRES(m,n)")
    try:
        with contextlib.redirect_stdout(o): exec(compile(Z,'c','exec'),{'__name__':'__main__','APRES':apres,'AVANT':avant})
    except SystemExit as e:
        if e.code: print(o.getvalue()[-600:]); raise
    L=[l for l in o.getvalue().splitlines() if 'niveau' in l]; return st,EX,(L or ['?'])[0][:90]
R=[tour(False),tour(True)]
for t,(st,EX,l) in zip(('sans','avec'),R): N=st['img'] or 1; print(f"{t} | {l} | ligne pleine {100*st['pleine']/N:.1f} % table pleine {100*st['table']/N:.1f} %"+(f" | au plan {st['plan']/N:.2f}/image, {100*st['exp']/N:.0f} % des images, entrees {st['entrees']}, cases {st['cases']/N:.0f} (max {st['maxcases']}), images fausses {st['faux']} {EX[:3]}" if t=='avec' else ''))
