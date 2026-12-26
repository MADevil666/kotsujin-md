"""exp_court.py REF DEBUT FIN : explosions abregees (exp_tri, jeu.c). Une explosion cachee ne doit jamais revenir ; combien sont cachees, a quelle vue, et reste-t-il toujours une explosion montree quand il y en a ; l'etat du jeu reste compare a l'original"""
import sys,struct,io,contextlib,collections
nom,A,B=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); sys.argv=['compare.py',nom,str(B)]
S=open('compare.py',encoding='utf8').read(); x="m.appel('jeu_image'); m.appel('jeu_anime')"; assert x in S
st=collections.Counter(); vues=collections.Counter(); ex=[]; av={}; D=[0]
def avant(m,n):
    if n==0: m.u.mem_write(0x320000,bytes(0x3000)); m.p32('texte',0x320000); m.p32('corps_t',0x322000); m.u.mem_write(m.sym['bal_t'],struct.pack('>II',0x321000,0x321800)); m.p16('bal_tuile',0xC063); m.p16('bal_comp',0xC2BC)
    if n>=A:
        m.p8('texte_n',0); m.p8('bal_pret',1)
        for v in('ray_on','exp_on','corps_on','exp_court'): m.p16(v,1)
def entre(m,n):
    if n>=A: D[0]=m.lire('f1707',1)[0]; m.p8('f1707',D[0]&0x7F)
def apres(m,n):
    if n<A: return
    m.p8('f1707',D[0]); en=m.lire('enn',56*128); oc=m.lire('occ',128); h=m.lire('exp_h',16); nd=m.u16('exp_dn'); vus={v&127 for v in m.lire('exp_d',24)[:nd]}; st['images']+=1; tot=0; cach=0; cur={}
    for i in range(128):
        if oc[i]==255: continue
        if (struct.unpack_from('>H',en,56*i+14)[0]&0xFFFE)*2>=584: continue
        q=(struct.unpack('>I',m.lire('pat',4,(struct.unpack_from('>H',en,56*i+14)[0]&0xFFFE)*2))[0]-m.sym['IM'])//58
        if q not in(86,87,88): continue
        b=h[i>>3]>>(i&7)&1; vue=en[56*i+5]; age=(vue,en[56*i+7],en[56*i+6]); tot+=1; cach+=b; cur[i]=(b,q,vue)
        if b and i in vus: ex.append(('CACHEE ET MONTREE',n,i))
        p=av.get(i)
        if p and p[0] and not b and p[1]==q and vue>=p[2] and not(vue==0 and en[56*i+7]<=4): ex.append(('REVENUE',n,i,p,cur[i]))
        if b and not(p and p[0]): vues[vue]+=1
        if not p or p[2]>vue: st['explosions']+=1
    av.clear(); av.update(cur); st['cachees (images x explosions)']+=cach; st['presentes (idem)']+=tot; st['images avec explosion']+=tot>0
    if tot and not vus: st['aucune montree']+=1; st['dont table pleine']+=(struct.unpack('>I',m.lire('satp',4))[0]-struct.unpack('>I',m.lire('sat',4))[0])//8>=80
o=io.StringIO(); Z=S.replace(x,"AVANT(m,n); m.appel('jeu_image'); ENTRE(m,n); m.appel('jeu_anime'); APRES(m,n)")
with contextlib.redirect_stdout(o):
    try: exec(compile(Z,'c','exec'),{'__name__':'__main__','AVANT':avant,'APRES':apres,'ENTRE':entre})
    except SystemExit: pass
print(o.getvalue().strip().split('\n')[0][:90]); print(' ',dict(st)); print('  cachees a la vue :',sorted(vues.items())); print('  fautes',len(ex),ex[:4])
