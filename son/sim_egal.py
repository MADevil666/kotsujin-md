"""sim_egal.py ANCIEN.s MORCEAU BRUIT : meme son avant et apres une retouche du pilote (suite des ecritures YM hors compteurs, et PSG), sans changement de morceau"""
import sys; from sim_jingle import *
def suite(code,k,b):
    rom=open(S.M+'kotsujin.bin','rb').read(); src=open('sim_jingle.py').read().replace('int(.9*60)','30').replace('n==j:','n==-1:'); g={'__name__':'x','__file__':'sim_jingle.py'}; exec(compile(src,'s','exec'),g); z,_=g['essai'](k,k,b,3.3,.4,5500,1.2,code,rom); y=[];p=[];ad=None
    for t,h,q,v,pc in z.log:
        if h=='p': p.append(v)
        elif h=='a': ad=(q,v)
        elif ad[1] not in(0x27,0x2A,0x2B): y.append((ad,v))
    return y,p
a=sys.argv; A=suite(S.pilote(a[1]),int(a[2]),int(a[3])); B=suite(S.pilote(),int(a[2]),int(a[3]))
for n,x,y in zip(('FM','PSG'),A,B): m=min(len(x),len(y)); print(a[2:],n,len(x),len(y),'identiques' if x[:m]==y[:m] and abs(len(x)-len(y))<9 else 'DIFFERENTS a %d'%next((i for i in range(m) if x[i]!=y[i]),m))
