"""cd_parcours.py suite|perdu|demos|pause7|options cd|sans : parcours complets ; etat a chaque image et photos -> test/res/p_*.pkl"""
import sys,os,pickle; sys.path.insert(0,'test'); from gpgx import *
sc,m=sys.argv[1:3]; S=symboles('.'); a=S['etat']; j=Jeu('kotsujin.bin',m=='cd',f'p{sc}{m}'); R=j.r; T=[]; PH=[]; t=0; J=[]
def etat(): return (R(a+40),R(a),R(a+2),R(a+4),j.r32(a+6),R(a+42),R(a+12))
der=None
def av(n=1):
    global t,der
    for _ in range(n):
        j.trames(); t+=1; e=etat()
        if e!=der: T.append(e); der=e
def photo(nom): PH.append((nom,j.photo())); 
def presse(b,n=4): j.joy.add(B[b]); av(n); j.joy.discard(B[b]); av(n)
def attend(f,mx,nom):
    for i in range(mx):
        if f(): return True
        av()
    J.append(f'ATTENTE TROP LONGUE : {nom} (niveau {R(a+40)} image {R(a)} mode {R(a+12)} bilan {R(a+42)})'); return False
mode=lambda: R(a+12)
while mode()!=3 and t<2500:
    if mode()==7 and t%8<4: j.joy.add(3)
    else: j.joy.discard(3)
    av()
j.joy.clear(); av(30); photo('titre'); J.append(f'titre a {t}')
if sc in('suite','options'):
    if sc=='options': j.ram[(S['cad30']&0xFFFF)>>1]; [None for _ in ()]
    if sc=='options':
        for k in('cad30','simple'):
            ad=S[k]&0xFFFF; v=j.r(ad); j.w(ad,(v&0xFF00|1) if ad&1 else (v&0xFF|0x100))
    for b in 'UP UP DOWN DOWN LEFT RIGHT LEFT RIGHT'.split(): presse(b,3)
    photo('code'); presse('START'); attend(lambda: mode()==2 and R(a)>5,400,'depart')
    for niv in range(1,7):
        attend(lambda: R(a+40)==niv and R(a)>=60 and R(a)<4000,3000,f'niveau {niv}'); photo(f'niv{niv} debut'); j.joy.add(B['A'])
        attend(lambda: R(a)>=(400 if niv<6 else 100),1500,f'niv{niv} 400'); photo(f'niv{niv} 400'); j.joy.discard(B['A'])
        if niv<6:
            j.w(a+44,1); attend(lambda: R(a+42) not in(0xFF,),600,'bilan'); av(200); photo(f'niv{niv} bilan'); J.append(f'niveau {niv} fini a {t}')
        else: attend(lambda: mode()!=2,9000,'fin'); photo('apres la fin'); J.append(f'fin a {t}, mode {mode()}')
    if mode()==6:
        av(100); photo('saisie'); [presse('A') for _ in range(4)]; av(60); photo('saisie2')
        for _ in range(4): presse('LEFT'); presse('A')
        attend(lambda: mode()==5,1500,'classement')
    av(120); photo('classement'); attend(lambda: mode()==3,2500,'titre'); av(20); photo('titre fin')
if sc=='perdu':
    presse('START'); attend(lambda: mode()==2 and R(a)>5,400,'depart'); av(200); presse('START'); av(40); photo('pause'); i=R(a); av(60); J.append(f'pause : image {i} puis {R(a)}'); presse('START'); av(60); J.append(f'reprise : image {R(a)}')
    def mort(): return mode()==6 or R(a) in(der0,)
    im=[0,0]
    def fige():
        if R(a)==im[0]: im[1]+=1
        else: im[0]=R(a); im[1]=0
        return im[1]>40 or mode()!=2
    for v in range(2):
        attend(fige,14000,'mort'); J.append(f'fige a image {R(a)} mode {mode()} t {t}'); av(30); photo(f'continue {v}')
        if mode()==6: av(60); photo('nom'); [presse('A') for _ in range(4)]; av(80); photo('continue apres nom')
        if v==0: presse('START'); av(60); photo('reprise'); im[1]=0; J.append(f'continue : image {R(a)} mode {mode()}')
        else: presse('DOWN'); presse('START'); av(100); photo('game over'); attend(lambda: mode()==5,1500,'classement'); av(100); photo('classement')
    attend(lambda: mode()==3,2500,'titre'); photo('titre fin')
if sc=='demos':
    for d in range(4):
        attend(lambda: mode()==0 and 0<R(a)<30,3000,f'demo {d}'); J.append(f'demo {d} niveau {R(a+40)} a {t}'); attend(lambda: R(a)>=1500,9000,'1500'); photo(f'demo {d}'); attend(lambda: mode()!=0,14000,'fin demo'); J.append(f'  finie a {t}'); av(120); photo(f'classement {d}')
if sc=='pause7':
    presse('DOWN'); presse('START'); attend(lambda: mode()==2 and R(a)>5,400,'depart'); av(300); presse('START'); av(40); photo('retry'); presse('DOWN'); presse('START'); av(80); photo('non'); presse('START'); av(40); presse('UP'); presse('START'); av(150); photo('oui'); J.append(f'recommence : image {R(a)}')
pickle.dump((T,PH,J),open(f'test/res/p_{sc}_{m}.pkl','wb'))
