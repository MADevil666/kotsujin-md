import sys,random; import sim_jingle as J
from sim_jingle import *
rom=open(S.M+'kotsujin.bin','rb').read(); code=S.pilote(); random.seed(int(sys.argv[1])); import time; d=time.time(); n=mal=0; pire=[]
_=J.essai
src=open('sim_jingle.py').read().replace('int(.9*60)','14'); g={'__name__':'x','__file__':'sim_jingle.py'}; exec(compile(src,'s','exec'),g)
while time.time()-d<70:
    b=random.choice((16,17,2,20,21)); ph=random.random(); te=random.uniform(3500,7500); z,t0=g['essai'](random.choice((1,2,3,4,5)),11,b,random.choice((0,3.3)),ph,te,.2,code,rom); H,s=analyse(z,t0); n+=1
    ap=[(round(t,1),v) for t,v in H if t>=0]; fin=ap[-1][1] if ap else H[-1][1]; der=max([t for t,v in ap if min(v)<15],default=0)
    # sons PSG apres la coupure (premier etat tout muet) 
    m=next((t for t,v in ap if min(v)==15),None); re_=[(t,v) for t,v in ap if m is not None and t>m and min(v)<15]
    if min(fin)<15 or re_: mal+=1; pire.append((b,round(ph,2),round(te),'fin',fin,'muet a',m,'reveil',re_[:4]))
print(n,'essais,',mal,'avec un bruitage qui se reveille apres la coupure'); [print(' ',p) for p in pire[:6]]
