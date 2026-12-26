"""volets.py REF DEBUT FIN [PAS] : pieces de decor au plan A (vol_prepare, vol_fin). Une image sur PAS : l'ecran compose comme par la puce (sprites haut > A haut > sprites bas > A bas) doit etre,
point par point, celui ou les pieces sont des sprites a leur rang ; une case, une tuile ; ni etoile, ni fumee, ni boulette dessus ; l'etat du jeu reste compare a l'original"""
import sys,struct,io,contextlib,collections,re,os,numpy as np
nom,A,B=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); PAS=int(sys.argv[4]) if len(sys.argv)>4 else 5; sys.argv=['compare.py',nom,str(B)]
S=open('compare.py',encoding='utf8').read(); x="m.appel('jeu_image'); m.appel('jeu_anime')"; assert x in S
d=open('../megadrive/src/sprites_d.c').read(); f=lambda n,p:[tuple(map(int,q)) for q in re.findall(p,d[d.index(n):].split('};')[0])]
P=f('PIECES[]',r'\{(-?\d+),(-?\d+),(-?\d+),(-?\d+),0\}'); V=f('VUES[]',r'\{&PIECES\[(\d+)\],(\d+),(\d+)\}'); K=f('BLOCS[]',r'\{(\d+)UL,(\d+)\}'); T=np.frombuffer(open('../megadrive/src/sprites.bin','rb').read(),np.uint8).reshape(-1,32); T=np.stack([T>>4,T&15],2).reshape(-1,8,8)
j=open('../megadrive/src/jeu_donnees.c').read(); IMV={int(a):int(b) for a,b in re.findall(r'0,(\d+),(?:-?\d+,){6}VUES\+(\d+),',j)}; st=collections.Counter(); ex=[]; D=[0]
def pose(g,own,t,y,x,w,h,fl,val):   # premier arrive, dessus
    t=t[:w*h].reshape(w,h,8,8).transpose(1,2,0,3).reshape(h*8,w*8); t=t[:,::-1] if fl&1 else t; t=t[::-1] if fl&2 else t
    y0,x0,y1,x1=max(y,0),max(x,0),min(y+h*8,200),min(x+w*8,224)
    if y1<=y0 or x1<=x0: return
    s=t[y0-y:y1-y,x0-x:x1-x]; G=g[y0:y1,x0:x1]; O=own[y0:y1,x0:x1]; m=(s>0)&(G==0); G[m]=s[m]; O[m]=val
def avant(m,n):
    if n==0: m.u.mem_write(0x320000,bytes(0x3000)); m.p32('texte',0x320000); m.p32('corps_t',0x322000); m.u.mem_write(m.sym['bal_t'],struct.pack('>II',0x321000,0x321800)); m.p16('bal_tuile',0xC063); m.p16('bal_comp',0xC2BC)
    if n>=A:
        m.p8('texte_n',0); m.p8('bal_pret',1)
        for v in('ray_on','exp_on','corps_on','exp_court','vol_on'): m.p16(v,1)
def entre(m,n):
    if n>=A: D[0]=m.lire('f1707',1)[0]; m.p8('f1707',D[0]&0x7F)
def apres(m,n):
    if n<A: return
    m.p8('f1707',D[0]); vn=m.u16('vol_n'); st['images']+=1; st['avec pieces au plan']+=vn>0; st['pieces']+=vn; st['manques']+=m.u16('aff_manques'); st['candidates']+=m.u16('vol_c')-vn
    if any(m.u.mem_read(0x320000,1344)): ex.append(('GRILLE NON VIDE',n))
    if not vn or n%PAS: return
    st['comparees']+=1; sat,satp,wa=(struct.unpack('>I',m.lire(s,4))[0] for s in('sat','satp','satp')); ns=(satp-sat)//8; q=struct.unpack('>'+'hHHh'*ns,m.u.mem_read(sat,8*ns)) if ns else (); bl=struct.unpack(f'>{2*len(K)}H',m.lire('bl',4*len(K)))
    rv={}
    for b in range(len(K)):
        if bl[2*b]:
            for k in range(K[b][1]): rv[bl[2*b]+k]=K[b][0]//32+k
    vl=m.lire('vol_l',20*vn); pg=m.u16('etopage'); nt=m.u16('neto'); C=struct.unpack(f'>{2*nt}H',m.lire('etoc',4*nt,pg*4*264)) if nt else (); vues=collections.Counter(C[::2])
    if nt>262: ex.append(('TROP DE CASES',n,nt))
    st['cases max']=max(st['cases max'],nt); tu=m.u16('vol_tu'); objs=[]
    for i in range(vn):
        e,oc_,pv,coul,dd,pos=struct.unpack_from('>HHIHHH',vl,20*i); pos=pos and 0xFFFF0000|pos; en=m.lire('enn',56,(e-m.sym['enn'])&0xFFFF); X,Y,im=struct.unpack_from('>hh',en,0)+struct.unpack_from('>H',en,14); num=(struct.unpack('>I',m.lire('pat',4,(im&0xFFFE)*2))[0]-m.sym['IM'])//58
        ax,ay=struct.unpack('>hh',m.lire('IM',4,58*num+18)); objs.append((pos or 1<<32,(X-ax)>>6,(Y-ay)>>6,num,coul)); st['non atteinte']+=not pos
    blocs={K[b][0]//32+k for b in VB for k in range(K[b][1])}
    # l'ecran de la puce
    g=np.zeros((200,224),np.uint8); own=np.zeros((200,224),np.uint8); AP=np.zeros((200,224),np.uint8); AH=np.zeros((200,224),bool); autre=np.zeros((200,224),bool)
    for k in range(nt):
        z=C[2*k]-0x4000; a=C[2*k+1]; r,c=z>>6,(z&63)>>1
        if c>=28 or r>=25: continue
        t=a&0x7FF; vol=t in rv and rv[t] in blocs
        if vues[C[2*k]]>1:
            if vol: ex.append(('CASE DOUBLE',n,r,c))
            continue
        if not vol: autre[r*8:r*8+8,c*8:c*8+8]=True; continue
        s=T[rv[t]]; s=s[:,::-1] if a>>11&1 else s; s=s[::-1] if a>>12&1 else s; AP[r*8:r*8+8,c*8:c*8+8]=s+((a>>9&0x30)*(s>0)).astype(np.uint8); AH[r*8:r*8+8,c*8:c*8+8]=a>>15; st['cases hautes']+=a>>15
    ref=np.zeros((200,224),np.uint8); ro=np.zeros((200,224),np.uint8); O=sorted(objs,key=lambda o:o[0]); k=0; fin,=struct.unpack('>I',m.lire('fin_e',4)); 
    def volet(o):
        p,b4,nb=V[IMV[o[3]]]
        for y,t,xx,ta in P[p:p+nb]: pose(ref,ro,T[K[b4//4][0]//32+(t&0x7FF):],o[2]+y-140,o[1]+xx-128,(ta>>2)+1,(ta&3)+1,t>>11&3,o[4]>>9&0x30)
    aa,ab=(struct.unpack('>I',m.lire(s,4))[0] for s in('arm_a','arm_b')); ordre=[i for i in range(ns) if aa<=sat+8*i<ab]; ordre=ordre and [i for i in range(ns) if sat+8*i<O[0][0] and i not in ordre]+ordre+[i for i in range(ns) if sat+8*i>=O[0][0] and i not in ordre] or list(range(ns))
    for i in ordre:
        while k<len(O) and O[k][0]<=sat+8*i and not aa<=sat+8*i<ab: volet(O[k]); k+=1
        y,tl,a,xx=q[4*i:4*i+4]; t=a&0x7FF
        if t not in rv: continue
        w,h=(tl>>10&3)+1,(tl>>8&3)+1; pose(ref,ro,T[rv[t]:],y-140,xx-128,w,h,a>>11&3,a>>9&0x30)
    while k<len(O): volet(O[k]); k+=1
    for i in range(ns):
        y,tl,a,xx=q[4*i:4*i+4]; t=a&0x7FF
        if t in rv: pose(g,own,T[rv[t]:],y-140,xx-128,(tl>>10&3)+1,(tl>>8&3)+1,a>>11&3,(a>>9&0x30)|(a>>15)|2)
    sh=(own&1)>0; spr=g>0; res=np.where(spr&sh,g|(own&0x30),np.where((AP>0)&AH,AP,np.where(spr,g|(own&0x30),AP))); rf=np.where(ref>0,ref|(ro&0x30),0); dif=(res!=rf)&~autre
    bord=dif[:,192:].sum(); st['points faux']+=int(dif.sum()); st['dont colonnes 24 a 27']+=int(bord); st['images fausses']+=dif.sum()>0
    if dif.any(): ys,xs=np.nonzero(dif); ex.append((n,int(dif.sum()),(int(ys.min()),int(xs.min()),int(ys.max()),int(xs.max()))))
VB=sorted({int(b) for b in re.findall(r'\{(\d+),-?\d+,\{',open('../megadrive/src/volets.c').read().split('VOL_I[]')[1].split('VOL_R')[0])})
o=io.StringIO(); Z=S.replace(x,"AVANT(m,n); m.appel('jeu_image'); ENTRE(m,n); m.appel('jeu_anime'); APRES(m,n)")
with contextlib.redirect_stdout(o):
    try: exec(compile(Z,'c','exec'),{'__name__':'__main__','AVANT':avant,'APRES':apres,'ENTRE':entre})
    except SystemExit: pass
print(o.getvalue().strip().split('\n')[0][:90]); print(' ',dict(st)); print('  fautes',len(ex),ex[:12])
