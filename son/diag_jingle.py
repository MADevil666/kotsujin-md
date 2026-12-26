"""diag_jingle.py SORTIE : paquet de 15 morceaux = le jingle (11) decompose, pour trouver sur console l'element qui fait du bruit. Le fichier normal n'est pas touche."""
import sys; SORTIE=sys.argv[1] if len(sys.argv)>1 else ''; A=sys.argv; sys.argv=['x']; import musique as M,xgm2; sys.argv=A
lire0=M.lire; FIN=164            # le premier son (voie 3) est seul pendant 164 battements, 1,18 s apres le debut
def patch(v,al=None,tl=None):
    a,b,f=v; a=list(a); b=list(b)
    if al: al(a)
    if tl: tl(b)
    return tuple(a),tuple(b),f
def seul(ev): return [[x for x in e if t<FIN and x[0]!='ssg' and x[1]==3] for t,e in enumerate(ev)]
def chg(ev,al=None,tl=None): return [[(g,c,patch(v,al,tl) if g in('on','etat') else v) for g,c,v in e] for e in ev]
def sans_reprise(ev):
    r=[];vu=False
    for e in ev:
        n=[]
        for g,c,v in e:
            if g=='off': continue
            if g=='on' and vu: g='etat'
            vu=vu or g=='on'; n.append((g,c,v))
        r.append(n)
    return r
def bas(ev):
    P={0:(3,),1:(3,),2:(3,),3:(3,),4:(2,3),5:(1,2,3),6:(1,2,3),7:(0,1,2,3)}
    def f(v): a,b,q=v; b=list(b); [b.__setitem__(i,min(127,b[i]+20)) for i in P[a[20]&7]]; return a,tuple(b),q
    return [[(g,c,(max(0,v[0]-5),v[1]) if g=='ssg' else f(v) if g in('on','etat') else v) for g,c,v in e] for e in ev]
def z(i,x): return lambda l:l.__setitem__(i,x)
def pur(b): b[0]=b[1]=127
def lent(a):
    for i in range(4,8): a[i]=a[i]&0xC0|0x0E
V=[('jingle normal',lambda e:e,()),
('premier son seul',seul,()),
('jingle sans le premier son',lambda ev:[[x for x in e if not(t<FIN and x[0]!='ssg' and x[1]==3)] for t,e in enumerate(ev)],()),
('sans PSG',lambda e:e,('P',)),
('PSG seul',lambda e:e,('F',)),
('premier son seul, sur la voie FM 1',lambda ev:[[(g,0,v) for g,c,v in e] for e in seul(ev)],()),
('premier son seul, note non reprise',lambda ev:sans_reprise(seul(ev)),()),
('premier son seul, sans retroaction',lambda ev:chg(seul(ev),z(20,0x04)),()),
('sans la voie FM 6',lambda e:e,('F5',)),
('voie FM 6 seule',lambda e:e,('F0','F1','F2','F3','F4','P')),
('aucune note',lambda ev:[[] for e in ev],()),
('jingle normal',lambda e:e,()),
('premier son seul, sinus purs',lambda ev:chg(seul(ev),None,pur),()),
('premier son seul, attaque lente',lambda ev:chg(seul(ev),lent),()),
('jingle normal, 15 dB plus bas',bas,())]
if __name__=='__main__':
    R=[]
    for n,f,m in V:
        M.lire=lambda k,f=f:(f(lire0(k)[0]),)+lire0(k)[1:]; F,P,d,i=M.convertir(11,m); R.append((F,P,d)); print(len(R)-1,n,i['notes'],'notes')
    b,deb,t=xgm2.paquets([(R,[])],[]); open(SORTIE,'wb').write(b); print(len(b))
