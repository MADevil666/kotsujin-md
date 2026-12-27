"""cd_niveau.py N LIMITE GRAINE cd|sans [ROM] : un niveau entier avec le Mega-CD (comme niveau.lua) -> test/res/nivN.txt, photos"""
import sys,os; sys.path.insert(0,'test'); from gpgx import *
N,LI,GR=map(int,sys.argv[1:4]); m=sys.argv[4]; P=os.environ.get('PROJET',os.getcwd()); V=os.environ.get('PREFIXE',''); a=symboles(P)['etat']; j=Jeu(sys.argv[5] if len(sys.argv)>5 else 'kotsujin.bin',m=='cd',f'niv{N}{m}{V}'); R=j.r
O='test/res/'+V+('' if m=='cd' else 'sans_'); f=open(f'{O}niv{N}.txt','w')
for i in range(1500):
    if R(a+12)==7 and i%8<4: j.joy.add(3)
    else: j.joy.discard(3)
    j.trames()
    if R(a+12)==3: break
j.joy.clear(); j.w(a+48,1)
while R(a)<20: j.trames()
OPT=os.environ.get('OPTIONS'); S=symboles(P)
def options():                        # a chaque trame : l'image en cours la-bas remettrait l'ancienne valeur
    if OPT:
        for k in('cad30','simple'): ad=S[k]&0xFFFF; v=R(ad); j.w(ad,(v&0xFF00|1) if ad&1 else (v&0xFF|0x100))
options(); j.w(a+34,GR>>16); j.w(a+36,GR); j.w(a+38,LI); j.w(a+32,N)
while R(a)>=20: options(); j.trames()
der=0; t=0; PAS=int(os.environ.get('PAS','0')); PH={}
while t<LI*3:
    j.trames(); t+=1; n=R(a)
    if n!=der:
        der=n; f.write(' '.join(map(str,(n,R(a+18),R(a+20),R(a+22),R(a+24),R(a+2),R(a+4),j.r32(a+6),R(a+14),R(a+16),R(a+50),R(a+28))))+'\n')
        if PAS and n%PAS==0: PH[n]=(j.photo(),R(a+50)); der=R(a); t+=1
    if R(a+12)==1: break
f.close()
if PAS: np.savez_compressed(f'{O}photos{N}.npz',n=list(PH),im=np.array([v[0] for v in PH.values()]),al=[v[1] for v in PH.values()])
print(N,'fini a',der,'en',t,'trames')
