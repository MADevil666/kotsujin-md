"""cd_phases.py [NIVEAUX] : voyant READY aux changements de forme des boss et a la destruction des mini-boss. Un processus par niveau ; chaque forme (fiche) est affaiblie ici apres une seconde (niveau 7 : un bras, puis l'autre, puis le corps ; AGES change ces attentes).
Affiche l'image ou chaque forme apparait ou disparait, et le debut de chaque clignotement (voy de sub.c)."""
import sys,subprocess,time,shutil
if len(sys.argv)<3 or sys.argv[1]!='un':
    N=sys.argv[1:] or list('123457'); P=[subprocess.Popen([sys.executable,__file__,'un',n],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True) for n in N]
    for n,p in zip(N,P): print(p.communicate()[0].strip()); shutil.rmtree('test/gpgx/sys_ph'+n,ignore_errors=True)
    raise SystemExit
sys.path.insert(0,'test'); from gpgx import *
FORMES={1:(32,54,133,56),2:(33,32,37,127,56),3:(117,116,125,166,56),4:(111,112,122,166,56),5:(181,184,188,56),7:(33,32,37,39,40,56)}
MINI={1:(30,),2:(67,),3:(37,),4:(40,194),5:(63,172,133,134,168,173),7:(67,)}   # mini-boss
n=int(sys.argv[2]); FORMES[n]+=MINI[n]; t0=time.time(); S=symboles('.'); a=S['etat']; T={l.split()[2]:int(l.split()[0],16) for l in open('out/sub/sub.sym') if len(l.split())==3}
sb=open('out/sub/sub.bin','rb').read(); j=Jeu('kotsujin.bin',True,'ph%d'%n); j.trames(120); b=[x-0x14000 for x in memoire_sub(sb[0x4000:0x4100])][-1]
o=lambda ad:C.string_at(b+(ad^1),1)[0]; m=lambda ad:o(ad)<<8|o(ad+1)
def w(ad,v): C.memset(b+(ad^1),v>>8,1); C.memset(b+((ad+1)^1),v&255,1)
while j.r(a+12)!=3: j.presse('START')
j.trames(30); j.w(a+48,1)
while j.r(a)<20: j.trames()
j.w(a+34,1234); j.w(a+36,777); j.w(a+38,39000); j.w(a+32,n)
while j.r(a)>=20: j.trames()
E,D=T['enn'],T['DAT']; im=-1; vus={}; ev=[]; av=3; fin=0; dern=-99; vu=set()
while time.time()-t0<58 and not(fin and im>fin+500):
    j.trames(); i=j.r(a)
    if i==im: continue
    if i<im: break
    im=i; dat=m(D)<<16|m(D+2); ici={}
    for k in range(128):
        e=E+k*56
        if not o(T['occ']+k)<255: continue
        q=(m(e+16)<<16|m(e+18))-dat
        if q%28==0 and q//28 in FORMES[n]: ici[(k,q//28)]=e
    boss=any(f!=56 for _,f in ici)
    for c in ici:
        if c not in vus: ev.append((im,('mini-boss %d' if c[1] in MINI[n] else 'forme %d')%c[1])); vus[c]=im
        e=ici[c]
        if c[1]!=56 and im-vus[c]>(eval(__import__("os").environ.get("AGES","{39:60,40:160,37:300}")).get(c[1],60) if n==7 else 60) and 1<m(e+22)<0x8000 and not m(e+34)&0x6000: w(e+22,1)
    for c,e in ici.items():
        if n==1 and c[1]==30 and im-vus[c]>300: w(e,m(T['jou']))        # le pilote automatique ne le vise pas : mis devant ses tirs
    for c in list(vus):
        if c not in ici: ev.append((im,'%d partie'%c[1])); del vus[c]; fin=im if c[1]==56 else fin
    v=o(T['voy'])
    if not v&2 and im-dern>8: ev.append((im,'** READY clignote'))
    if not v&2: dern=im
print('niveau %d (%d s, derniere image %d) :'%(n,time.time()-t0,im),' | '.join('%d %s'%x for x in ev))
