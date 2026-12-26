"""cachees.py REF FIN : empreinte de exp_h (explosions cachees) a chaque image, allegement 1 et 2 en alternance ; a comparer entre deux versions du code"""
import sys,io,contextlib,hashlib
nom,B=sys.argv[1],sys.argv[2]; sys.argv=['compare.py',nom,B]
S=open('compare.py',encoding='utf8').read(); x="m.appel('jeu_image'); m.appel('jeu_anime')"; assert x in S
EMPR_=hashlib.md5(); TOT_=[0,0]
def note_(m): d=m.lire('exp_h',16); EMPR_.update(bytes(d)); EMPR_.update(m.lire('exp_hn',2)); TOT_[0]+=1; TOT_[1]+=sum(bin(v).count('1') for v in d)
S=S.replace(x,"m.p16('exp_court',1); m.p8('allege',1+(n//64&1)); "+x+"; note_(m)")
with contextlib.redirect_stdout(io.StringIO()): exec(compile(S,'c','exec'),globals())
print(nom,TOT_,EMPR_.hexdigest())
