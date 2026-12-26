"""boulettes.py REF DEBUT FIN : boulettes en cases du plan A (bal_plan force a partir de DEBUT). Peint cases + tuiles composees + boulettes restees en sprites,
et compare point par point avec les memes boulettes peintes une a une dans l'ordre de l'original. Etat du jeu compare aussi (compare.py)."""
import sys,struct,io,contextlib,numpy as np
nom,A,B=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); sys.argv=['compare.py',nom,str(B)]
S=open('compare.py',encoding='utf8').read(); x="m.appel('jeu_image'); m.appel('jeu_anime')"; assert x in S
D='../megadrive/src/'; TU=open(D+'bal_tuiles.bin','rb').read(); BASE=0xC000+100   # numeros factices : fixes 100.., composees 700..
COMP=0xC000+700; TX,T0,T1=0x320000,0x321000,0x321800
def tuile(b): return np.array([[b[i*4+j//2]>>(4 if j%2==0 else 0)&15 for j in range(8)] for i in range(8)],np.uint8)
ST=dict(img=0,b=0,plan=0,comp=0,cas=0,faux=0,maxc=0,maxn=0,grille=0,trois=0); EX=[]; FORME=None
def formes(m):
    F=[]
    d=m.lire('IM',58); pv,=struct.unpack('>I',d[30:34])
    for v in range(4):
        p,b4,n=struct.unpack('>IHH',m.u.mem_read(pv+8*v,8)); y,tu,x_,ta=struct.unpack('>hHhH',m.u.mem_read(p,8)); pos,nt=struct.unpack('>IH',m.u.mem_read(m.sym['BLOCS']+6*(b4>>2),6)); a=tuile(bytes(m.u.mem_read(m.sym['SPR_TUILES']+pos,32)))
        if tu>>11&1: a=a[:,::-1]
        if tu>>12&1: a=a[::-1]
        F.append((a,b4>>2))
    return F
def avant(m,n):
    global FORME
    if n==0: FORME=formes(m); m.u.mem_write(TX,bytes(0x2000)); m.p32('texte',TX); m.u.mem_write(m.sym['bal_t'],struct.pack('>II',T0,T1)); m.p16('bal_tuile',BASE-1); m.p16('bal_comp',COMP)
    if n>=A: m.p8('bal_pret',1); m.p8('texte_n',0)
DEMO=[0]
def entre(m,n):   # drapeau demo leve pour le dessin seulement : il commande aussi la vie supplementaire
    if n>=A: DEMO[0]=m.lire('f1707',1)[0]; m.p8('f1707',DEMO[0]&0x7F)
def rend(m,n):
    if n>=A: m.p8('f1707',DEMO[0])
def apres(m,n):
    if n<A: return
    k=m.u16('njrn'); J=[struct.unpack('>hhHH',m.lire('journal',8*k)[8*i:8*i+8]) for i in range(k)]; Bx=[(((x-224)>>6),((y-224)>>6),v) for x,y,im,v in J if im==0]
    V=np.zeros((240,264),np.uint8); vu=np.zeros((240,264),np.uint8)
    for a,b,v in reversed(Bx):
        if a<=-8 or a>=224 or b<=-8 or b>=200: continue
        z=V[20+b:28+b,20+a:28+a]; f=FORME[v][0]; z[f>0]=f[f>0]; vu[20+b:28+b,20+a:28+a]+=f>0
    P=np.zeros((240,264),np.uint8); ns=(struct.unpack('>I',m.lire('satp',4))[0]-struct.unpack('>I',m.lire('sat',4))[0])//8; sat=bytes(m.u.mem_read(struct.unpack('>I',m.lire('sat',4))[0],8*ns)); LO={}
    for i,(a,b4) in enumerate(FORME):
        t,=struct.unpack('>H',m.u.mem_read(m.sym['bl']+4*b4,2)); LO[t]=LO.get(t,[])+[i] if t else []
    nsp=0
    for i in reversed(range(ns)):
        y,tl,at,x_=struct.unpack('>HHHH',sat[8*i:8*i+8]); t=at&0x7FF
        if t in LO and LO[t] and tl>>8==0:
            # retournements : la vue exacte se retrouve par ses points
            pos,_n=struct.unpack('>IH',m.u.mem_read(m.sym['BLOCS']+6*FORME[LO[t][0]][1],6)); q=tuile(bytes(m.u.mem_read(m.sym['SPR_TUILES']+pos,32))); q=q[:,::-1] if at>>11&1 else q; q=q[::-1] if at>>12&1 else q
            a,b=x_-128,y-140; nsp+=1
            if not(-20<=a<=230 and -20<=b<=206): continue
            z=P[20+b:28+b,20+a:28+a]; z[q>0]=q[q>0]
    nn=m.u16('neto'); e,=struct.unpack('>I',m.lire('etocp',4)); C=[struct.unpack('>HH',m.u.mem_read(e+4*i,4)) for i in range(nn)]; nc=m.u16('bal_nc'); pg=m.u16('bal_page'); pc=[T0,T1][pg]; nb=0; vus=set()
    for h,t in C:
        if not t&0x8000: continue
        nb+=1; c=(h-0x4000)//2; cx,cy=c%32,c//32; assert cx<28 and cy<25 and (cx,cy) not in vus,(n,cx,cy); vus.add((cx,cy)); r=t&0x7FF
        if r>=700: g=r-700; assert g<nc; q=tuile(bytes(m.u.mem_read(pc+32*g,32)))
        else:
            r-=100; assert 0<=r<len(TU)//32,(n,r); q=tuile(TU[32*r:32*r+32])
            q=q[:,::-1] if t>>11&1 else q; q=q[::-1] if t>>12&1 else q
        z=P[20+cy*8:28+cy*8,20+cx*8:28+cx*8]; z[q>0]=q[q>0]
    v0,p0=V[20:220,20:244],P[20:220,20:244]; f=v0!=p0; w=vu[20:220,20:244]
    ST['img']+=1; ST['b']+=len(Bx); ST['plan']+=len(Bx)-nsp; ST['comp']+=nc; ST['cas']+=nb; ST['maxc']=max(ST['maxc'],nc); ST['maxn']=max(ST['maxn'],nn); ST['grille']+=any(m.u.mem_read(TX,1344))
    dur=f&(w<2)   # hors chevauchement : aucune excuse
    if dur.any() and len(EX)<3 and ns<80: EX.append((n,int(dur.sum()),[tuple(map(int,q)) for q in np.argwhere(dur)[:4]],ns))
    ST['faux']+=int(dur.any() and ns<80); ST['trois']+=int(f.sum()) if ns<80 else 0; ST['deux']=ST.get('deux',0)+(int((f&(w==2)).sum()) if ns<80 else 0)
S=S.replace(x,"AVANT(m,n); m.appel('jeu_image'); ENTRE(m,n); m.appel('jeu_anime'); REND(m,n); APRES(m,n)"); o=io.StringIO()
try:
  with contextlib.redirect_stdout(o): exec(compile(S,'c','exec'),{'__name__':'__main__','APRES':apres,'AVANT':avant,'ENTRE':entre,'REND':rend})
except SystemExit as e:
  if e.code: print(o.getvalue()[-600:]); raise   # ne plus s'arreter sans rien dire
L=[l for l in o.getvalue().splitlines() if 'niveau' in l]; print(L[0][:110] if L else o.getvalue()[-300:]); I=ST['img'] or 1
print(f"{nom} {ST['img']} images : {ST['b']/I:.1f} boulettes rondes, {ST['plan']/I:.1f} au plan ; cases {ST['cas']/I:.1f}, page au plus {ST['maxn']} ; composees {ST['comp']/I:.1f} (max {ST['maxc']}) ; images fausses {ST['faux']} {EX} ; points d'ordre different dans les chevauchements {ST['trois']}, dont a deux boulettes {ST['deux']} ; grille non vide {ST['grille']}")
