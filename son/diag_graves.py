"""diag_graves.py SORTIE : 15 morceaux autour des voies FM 2 (gauche) et FM 6 (droite) du jingle, celles qui gresillent sur la console"""
import sys; from diag_jingle import M,xgm2,lire0,chg,sans_reprise,lent,bas
G=(1,5)
def duo(ev): return [[x for x in e if x[0]!='ssg' and x[1] in G] for e in ev]
def sur(ev,f): return [[(g,c,f(v)) if g in('on','etat') and c in G else (g,c,v) for g,c,v in e] for e in ev]
def octave(n): return lambda v:(v[0],v[1],v[2]+0x800*n)
def centre(v): a=list(v[0]); a[21]=0xC0; return tuple(a),v[1],v[2]
def sinus(v):
    b=list(v[1])
    for i in ((0,1,2) if v[0][20]&7==3 else (0,)): b[i]=127
    return v[0],tuple(b),v[2]
def fb0(v): a=list(v[0]); a[20]&=7; return tuple(a),v[1],v[2]
def une(ev):
    a,b=(sans_reprise([[x for x in e if x[1]==c] for e in duo(ev)]) for c in G); return [x+y for x,y in zip(a,b)]
V=[('les deux voies, comme dans le jingle',duo,()),
('les deux au centre',lambda e:sur(duo(e),centre),()),
('une octave plus haut',lambda e:sur(duo(e),octave(1)),()),
('deux octaves plus haut',lambda e:sur(duo(e),octave(2)),()),
('sinus purs, memes notes graves',lambda e:sur(duo(e),sinus),()),
('sans retroaction',lambda e:sur(duo(e),fb0),()),
('sur les voies FM 1 et FM 3',lambda ev:[[(g,{1:0,5:2}[c],v) for g,c,v in e] for e in duo(ev)],()),
('sans reprise de note',une,()),
('attaque lente',lambda ev:chg(duo(ev),lent),()),
('15 dB plus bas',lambda ev:bas(duo(ev)),()),
('jingle entier sans ces deux voies',lambda e:e,('F1','F5')),
('jingle normal',lambda e:e,()),
('jingle, ces deux voies une octave plus haut',lambda e:sur(e,octave(1)),()),
('jingle, ces deux voies au centre',lambda e:sur(e,centre),()),
('jingle, ces deux voies en sinus',lambda e:sur(e,sinus),())]
if __name__=='__main__':
    R=[]
    for n,f,m in V:
        M.lire=lambda k,f=f:(f(lire0(k)[0]),)+lire0(k)[1:]; F,P,d,i=M.convertir(11,m); R.append((F,P,d)); print(len(R)-1,n,i['notes'],'notes')
    b,deb,t=xgm2.paquets([(R,[])],[]); open(sys.argv[1],'wb').write(b); print(len(b))
