"""bruits.py : bruitages releves (bruits.json, SSG 3) -> megadrive/src/bruits.c : suites d'octets PSG (voie 3 et bruit), un paquet par battement.
SSG son + bruit = produit logique des deux : son a -6 dB, bruit a -3 dB du volume du son seul. Bruit PSG : trois debits fixes, le plus proche est pris.
Son sous 109 Hz : avec bruit, arrete a 109 Hz ; seul, bruit periodique du PSG cadence par la voie 3 (impulsion au 1/16, meme hauteur que l'original)."""
import json,os; D=os.path.dirname(os.path.abspath(__file__)); L=json.load(open(D+'/bruits.json')); PSGR=3579545/32/(7987200/64)
PRIO=[0,100,90,1,1,1,80,75,70,70,70,70,30,30,60,1,40,40,40,1,0,0,0,0,0,0,50]; b=open(D+'/../sourcepc98/COTSUJIN.COM','rb').read(); PRIO=list(b[0xB34A-256:0xB34A-256+27]); DUR=[0]+[b[0xB315-256+2*n]|b[0xB316-256+2*n]<<8 for n in range(1,27)]
TICK=144*(1024-654)/7987200; PLUS=0                    # PLUS : pas de 2 dB retires a tous les bruitages
def db(v,p): return 15 if v<=0 else max(0,min(14,int((15-v)*1.5+p+PLUS+.5)))
def etats(o):
    grave=max([x[0] for x in o if x[4] and x[1]] or [0])*PSGR>1023.5 and not any(x[3] for x in o if x[4]); t0=None; E=[]
    for t,(p,s,n,br,v,pe,f) in enumerate(o):
        if f>=0: t0=t
        if v&16: v=max(0,15-(t-(t0 or 0))*TICK/(16*16*pe/1996800))       # enveloppe descendante (forme 9)
        P=max(1,p*PSGR); r=124800/max(1,n); m=0 if r>=4943 else 1 if r>=2472 else 2
        if v<=0 or not(s or br): E.append((None,15,None,15))
        elif grave: E.append((max(1,round(P/16)),15,3,db(v,0)))          # E3 : bruit periodique, cadence de la voie 3 muette
        elif s and br: E.append((min(1023,round(P)),db(v,3),4|m,db(v,1.5)))
        elif s: E.append((min(1023,round(P)),db(v,0),None,15))
        else: E.append((None,15,4|m,db(v,0)))
    return E
def octets(E):
    out=bytearray(); c=[None]*4
    for t,(p,vt,m,vb) in enumerate(E):
        if t<2: c=[None]*4                               # les deux premiers paquets sont complets
        o=[]
        if p is not None and p!=c[0]: o+=[0xC0|p&15,p>>4]; c[0]=p
        if m is not None and m!=c[2]: o+=[0xE0|m]; c[2]=m
        if vt!=c[1]: o+=[0xD0|vt]; c[1]=vt
        if vb!=c[3]: o+=[0xF0|vb]; c[3]=vb
        out+=bytes([len(o)]+o)
    return bytes(out)+b'\2\xdf\xff\xff'
if __name__=='__main__':
    d=bytearray(); deb=[0]
    for o in L: deb.append(len(d)); d+=octets(etats(o))
    open(D+'/../megadrive/src/bruits.c','w').write('/* GENERE par son/bruits.py : paquets [nombre, octets PSG], un par battement du pilote ; FF = fin */\n#include "jeu.h"\nconst U8 BRUITS[%d]={%s};\nconst U16 BRUIT_DEB[27]={%s};\nconst U16 BRUIT_DUREE[27]={%s};\nconst U8 BRUIT_PRIO[27]={%s};\n'%(len(d),','.join(map(str,d)),','.join(map(str,deb)),','.join(map(str,DUR)),','.join(map(str,PRIO)))); print(len(d),'octets',deb,DUR,PRIO)
