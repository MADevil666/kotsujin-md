"""relever_bruits.py : les 26 bruitages (NAX fonction 8, voie 6 = SSG 3), battement par battement, pendant le morceau 6 (silence) -> son/bruits.json
chaque battement : [periode du son, son ouvert, periode du bruit, bruit ouvert, volume (16 = enveloppe), periode d'enveloppe, forme]"""
import json; from concurrent.futures import ProcessPoolExecutor; from nax import *
def un(num):
    n=NAX(); n.joue('game/CO2_86.001')
    for _ in range(300): n.irq()
    n.log.clear(); n.appel(0x60,ax=0x800,dx=0x600|num); S={q:n.reg[q] for q in range(14)}; o=[]; i=0; trig=[]
    for t in range(2000):
        n.irq(); env=False
        for _,b,q,v in n.log[i:]:
            if q<14: S[q]=v; env|=q==13
        i=len(n.log); o.append([S[4]|(S[5]&15)<<8,1-(S[7]>>2&1),S[6]&31,1-(S[7]>>5&1),S[10]&31,S[11]|S[12]<<8,S[13] if env else -1])
    while len(o)>1 and o[-1][4]==0 and o[-2][4]==0: o.pop()
    return o
if __name__=='__main__':
    with ProcessPoolExecutor(7) as e: L=list(e.map(un,range(1,27)))
    json.dump(L,open('bruits.json','w'))
    for i,o in enumerate(L,1): v=[x for x in o if x[4]]; print(i,len(o),'son',sum(x[1] for x in v),'bruit',sum(x[3] for x in v),'periode',min(x[0] for x in v),max(x[0] for x in v),'np',sorted({x[2] for x in v if x[3]}),'vol',min(x[4] for x in v),max(x[4] for x in v),'env',{(x[5],x[6]) for x in o if x[4]>15})
