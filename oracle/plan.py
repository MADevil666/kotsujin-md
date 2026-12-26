"""plan.py REF DEBUT FIN : table des sprites reellement posee, sans puis avec les plans (boulettes, explosions, laser) : lignes pleines, table pleine, vaisseau coupe, pieces perdues.
Le jeu est mis hors demo pendant le dessin seulement (le drapeau commande aussi la vie supplementaire)."""
import os,sys,struct,io,contextlib,numpy as np; RAY=os.environ.get('RAY','1')=='1'; CO=os.environ.get('CO','1')=='1'; VOL=os.environ.get('VOL','1')=='1'; EC=eval(os.environ.get('EC','()'))   # EC='(d1,d2,vue)' : explosions abregees, reglages essayes
nom,A,B=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); sys.argv=['compare.py',nom,str(B)]
S=open('compare.py',encoding='utf8').read(); x="m.appel('jeu_image'); m.appel('jeu_anime')"; assert x in S
TX,T0,T1=0x320000,0x321000,0x321800
def tour(on):
    st=dict(img=0,pleine=0,table=0,vais=0,nv=0,perte=0); D=[0]; det={}
    def avant(m,n):
        if n==0: m.u.mem_write(TX,bytes(0x2000)); m.p32('texte',TX); m.p32('corps_t',0x322000); m.u.mem_write(m.sym['bal_t'],struct.pack('>II',T0,T1)); m.p16('bal_tuile',0xC063); m.p16('bal_comp',0xC2BC)
        if n>=A: m.p8('texte_n',0); m.p8('bal_pret',int(on)); m.p16('exp_on',int(on)); m.p16('ray_on',int(on and RAY)); m.p16('corps_on',int(on and CO)); m.p16('vol_on',int(on and VOL)); m.p16('exp_court',int(on and bool(EC))); EC and on and (m.u.mem_write(m.sym['exp_dist'],struct.pack('>3H',0,EC[0]*64,EC[1]*64)),m.p16('exp_fin',EC[2]))
    def entre(m,n):
        if n>=A: D[0]=m.lire('f1707',1)[0]; m.p8('f1707',D[0]&0x7F)
    def apres(m,n):
        if n<A: return
        m.p8('f1707',D[0]); satp,=struct.unpack('>I',m.lire('satp',4)); sat,=struct.unpack('>I',m.lire('sat',4)); ns=(satp-sat)//8; d=bytes(m.u.mem_read(sat,8*ns)) if ns else b''
        W=np.zeros(300,int); N=np.zeros(300,int); jx,jy=struct.unpack('>hh',m.lire('jou',4)); ax,ay=struct.unpack('>hh',m.lire('IM',4,58*29+18)); vx,vy=((jx-ax)>>6)+128,((jy-ay)>>6)+140; vu=0; coupe=0; perte=0
        for i in range(ns):
            y,tl,a,xx=struct.unpack('>hHHh',d[8*i:8*i+8]); w,h=((tl>>10&3)+1)*8,((tl>>8&3)+1)*8; y0=max(y-140,0); y1=max(y-140+h,y0)
            deb=(W[y0:y1]+w>320)|(N[y0:y1]>=20); perte+=int(deb.sum())*w
            if not vu and w*h>=700 and abs(xx-vx)<=5 and abs(y-vy)<=5: vu=1; coupe=int(deb.any())
            W[y0:y1]+=w; N[y0:y1]+=1
        st['img']+=1; st['pleine']+=int(W[:200].max()>320 or N[:200].max()>20); st['table']+=int(ns>=80); st['nv']+=vu; st['vais']+=coupe; st['perte']+=perte/1024
    o=io.StringIO(); Z=S.replace(x,"AVANT(m,n); m.appel('jeu_image'); ENTRE(m,n); m.appel('jeu_anime'); APRES(m,n)")
    try:
        with contextlib.redirect_stdout(o): exec(compile(Z,'c','exec'),{'__name__':'__main__','APRES':apres,'AVANT':avant,'ENTRE':entre})
    except SystemExit as e:
        if e.code: print(o.getvalue()[-600:]); raise
    return st
for t,on in (('sans',0),('avec',1))[int('SEUL' in os.environ):]: st=tour(on); N=st['img'] or 1; print(f"{nom} {A}-{B} {t} : ligne pleine {100*st['pleine']/N:5.1f} % | table pleine {100*st['table']/N:5.1f} % | vaisseau vu {100*st['nv']/N:3.0f} %, coupe {100*st['vais']/N:5.1f} % | surface perdue {st['perte']/N:5.2f} carres de 32x32")
