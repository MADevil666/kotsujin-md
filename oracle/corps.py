"""corps.py REF DEBUT FIN : corps du boss au plan A (corps_prepare, corps_filtre). Etat du jeu verifie par compare.py ; le corps recompose depuis ses cases = ses sprites a la meme place, point par point ;
aucune case d'etoile, de fumee ou de boulette dans son rectangle ; aucun sprite de lui ; tout sprite de moins de deux rangs apres les ennemis est prioritaire sur lui."""
import sys,re,struct,io,contextlib,collections,numpy as np
nom,A,B=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); sys.argv=['compare.py',nom,str(B)]
S=open('compare.py',encoding='utf8').read(); x="m.appel('jeu_image'); m.appel('jeu_anime')"; assert x in S
d=open('../megadrive/src/sprites_d.c').read(); f=lambda n,p:[tuple(map(int,q)) for q in re.findall(p,d[d.index(n):].split('};')[0])]
P=f('PIECES[]',r'\{(-?\d+),(-?\d+),(-?\d+),(-?\d+),0\}'); V=f('VUES[]',r'\{&PIECES\[(\d+)\],(\d+),(\d+)\}'); K=f('BLOCS[]',r'\{(\d+)UL,(\d+)\}'); T=np.frombuffer(open('../megadrive/src/sprites.bin','rb').read(),np.uint8).reshape(-1,32); T=np.stack([T>>4,T&15],2).reshape(-1,8,8)
CO=[[int(z) for z in re.findall(r'\d+',l)] for l in open('../megadrive/src/corps.c').read().split(']={')[1].split('}},')[0].split('}},\n')] if 0 else [[int(z) for z in re.findall(r'\d+',l)] for l in open('../megadrive/src/corps.c').read().split('[NCORPS]={')[1].strip().split('\n')]
j=open('../megadrive/src/jeu_donnees.c').read(); IMV={int(a):int(b) for a,b in re.findall(r'0,(\d+),(?:-?\d+,){6}VUES\+(\d+),',j)}
NOMS={int(a):b for a,b in re.findall(r'0,(\d+),(?:-?\d+,){6}VUES[^\n]*/\* ([\w.]+) \*/',j)}; st=collections.Counter(); ex=collections.defaultdict(list); D=[0]
def cadre(t,fl): t=t[:,::-1] if fl&1 else t; return t[::-1] if fl&2 else t
def attendu(c):   # le dessin d'origine, coin en 0,0
    p,b4,n=V[IMV[c[0]]]; g=np.zeros((104,136),np.uint8)
    for y,tu,xx,ta in P[p:p+n][::-1]:
        l,h=(ta>>2)+1,(ta&3)+1; t=T[K[b4//4][0]//32+(tu&0x7FF):][:l*h].reshape(l,h,8,8).transpose(1,2,0,3).reshape(h*8,l*8); t=cadre(t,tu>>11&3); m=t>0; g[y-140:y-140+h*8,xx-128:xx-128+l*8][m]=t[m]
    return g
ATT={c[0]:attendu(c) for c in CO}
def avant(m,n):
    if n==0: m.u.mem_write(0x320000,bytes(0x3000)); m.p32('texte',0x320000); m.p32('corps_t',0x322000); m.u.mem_write(m.sym['bal_t'],struct.pack('>II',0x321000,0x321800)); m.p16('bal_tuile',0xC063); m.p16('bal_comp',0xC2BC)
    if n>=A: m.p8('texte_n',0); m.p8('bal_pret',1); m.p16('ray_on',1); m.p16('exp_on',1); m.p16('corps_on',1)
def entre(m,n):
    if n>=A: D[0]=m.lire('f1707',1)[0]; m.p8('f1707',D[0]&0x7F)
def note_(k,n,v=0): st[k]+=1; ex[k].append((n,v))
def apres(m,n):
    if n<A: return
    m.p8('f1707',D[0]); e,=struct.unpack('>I',m.lire('corps_pl',4)); cand,=struct.unpack('>I',m.lire('corps_e',4)); st['images']+=1; st['manques']+=m.u16('aff_manques')
    if not cand: return
    occ=m.lire('occ',128)[(cand-m.sym['enn'])//56]!=255; pt,=struct.unpack('>I',m.lire('pat',4,(struct.unpack('>H',m.u.mem_read(cand+14,2))[0]&0xFFFE)*2)); num=(pt-m.sym['IM'])//58
    c=next((c for c in CO if c[0]==num),None)
    if not occ or not c: return
    st['corps present']+=1
    if not e:
        bl=struct.unpack(f'>{2*len(K)}H',m.lire('bl',4*len(K))); tp=m.u16('temps'); vifs=sorted((K[b][1],b) for b in range(len(K)) if bl[2*b] and (tp-bl[2*b+1])&0xFFFF<2); st['refus : '+('bouge' if m.u16('corps_n')<3 else 'memoire video')]+=1; st['tuiles vives (somme sur les refus)']+=sum(v[0] for v in vifs); ex['refus'].append((n,m.u16('corps_n'),sum(v[0] for v in vifs),vifs[-5:]))
    if not e: return
    st['corps au plan']+=1; X=Y=0; q_=e
    while 1:
        z=m.u.mem_read(q_,56); f1,=struct.unpack_from('>H',z,34)
        if f1&4 and q_!=e: a_,b_=struct.unpack_from('>hh',z,8); X+=a_; Y+=b_; break
        a_,b_=struct.unpack_from('>hh',z,0); X+=a_; Y+=b_
        if not f1&0x100: break
        q_,=struct.unpack_from('>I',z,38)
    st['accroche']+=q_!=e; X=(X+32768)%65536-32768; Y=(Y+32768)%65536-32768; ax,ay=struct.unpack('>hh',m.lire('IM',4,58*num+18)); x0,y0=(X-ax)>>6,(Y-ay)>>6; pos=m.u16('corps_pos'); cx,cy=(pos&63)>>1,(pos>>6)&31; cy=cy-32 if cy==31 else cy
    st['touche']+=m.u16('corps_coul')==0x6000; bl=struct.unpack(f'>{2*len(K)}H',m.lire('bl',4*len(K))); M=struct.unpack('>192H',m.u.mem_read(0x322000,384)); g=np.zeros((96,128),np.uint8)
    if not bl[2*c[1]]: note_('BLOC ABSENT',n); return
    for k in range(192):
        v=M[k]
        if v and v&0xE000!=0xC000: note_('CARTE',n,k); break
        if v: g[k//16*8:k//16*8+8,k%16*8:k%16*8+8]=cadre(T[K[c[1]][0]//32+(v&0x7FF)-bl[2*c[1]]],v>>11&3)
    en=m.lire('enn',56*128); oc=m.lire('occ',128); nu=(e-m.sym['enn'])//56      # dans l'original, une place plus basse passe derriere le corps
    for i in range(nu):
        f1,=struct.unpack_from('>H',en,56*i+34)
        if oc[i]==255 or f1&0x100: st['derriere, accroches non verifies']+=oc[i]!=255; continue
        pt,=struct.unpack('>I',m.lire('pat',4,(struct.unpack_from('>H',en,56*i+14)[0]&0xFFFE)*2)); q=(pt-m.sym['IM'])//58; xx,yy=struct.unpack_from('>hh',en,56*i)
        if x0*64<xx<(x0+112)*64 and y0*64<yy<(y0+88)*64: st['derriere : '+NOMS.get(q,str(q))]+=1; ex['derriere '+NOMS.get(q,str(q))].append((n,i,xx>>6,yy>>6))
    a=ATT[num]; r=np.zeros_like(g); oy,ox=y0-cy*8,x0-cx*8; r[oy:,ox:]=a[:96-oy,:128-ox]
    if (r!=g).any(): note_('DESSIN',n,int((r!=g).sum()))
    pg=m.u16('etopage'); nt=m.u16('neto'); q=struct.unpack(f'>{2*nt}H',m.lire('etoc',4*nt,pg*4*264)) if nt else (); 
    for i in range(nt):
        z=q[2*i]-0x4000; 
        if z==56: st['cases otees']+=1; continue
        if cx<=(z&63)>>1<cx+c[3] and max(cy,0)<=z>>6<cy+c[4]: note_('CASE DANS LE CORPS',n,(hex(q[2*i]),hex(q[2*i+1])))
    sat,satp=(struct.unpack('>I',m.lire(s,4))[0] for s in('sat','satp')); fe,=struct.unpack('>I',m.lire('corps_s',4)); f2,=struct.unpack('>I',m.lire('fin_e',4)); st['corps non atteint (table pleine)']+=not fe; fe=fe or f2; ns=(satp-sat)//8; bs=V[IMV[num]][1]//4
    for i in range(ns):
        y,tl,at,xx=struct.unpack('>hHHh',m.u.mem_read(sat+8*i,8))
        if bl[2*bs] and bl[2*bs]<=at&0x7FF<bl[2*bs]+K[bs][1]: note_('SPRITE DU CORPS',n)
        w,h=((tl>>10&3)+1)*8,((tl>>8&3)+1)*8; y-=140; xx-=128
        if xx<x0+112 and xx+w>x0 and y<y0+88 and y+h>y0 and sat+8*i<fe and not at&0x8000: note_('SPRITE DERRIERE',n,(xx,y))
        if xx<x0+112 and xx+w>x0 and y<y0+88 and y+h>y0 and fe<=sat+8*i<f2: st['sprites derriere le corps']+=1; (at&0x8000) and note_('SPRITE DEVANT',n,(xx,y))
o=io.StringIO(); Z=S.replace(x,"AVANT(m,n); m.appel('jeu_image'); ENTRE(m,n); m.appel('jeu_anime'); APRES(m,n)")
with contextlib.redirect_stdout(o):
    try: exec(compile(Z,'c','exec'),{'__name__':'__main__','AVANT':avant,'APRES':apres,'ENTRE':entre})
    except SystemExit: pass
print(o.getvalue().strip().split('\n')[-2 if o.getvalue().count('\n')>1 else -1][:120]); print(o.getvalue().strip().split('\n')[0][:140]); print(dict(st)); print({k:v[:4] if k!='refus' else v[::120] for k,v in ex.items()})
