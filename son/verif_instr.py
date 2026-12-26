"""verif_instr.py [fm] : instruments joues par le portage contre les ecritures du vrai NAX, registre par registre, a chaque battement ou la voie sonne. Lecture des deux cotes refaite ici, sans passer par lire()."""
import sys; sys.dont_write_bytecode=True; import musique as M,numpy as np,math,collections
V=M.V; NOMS=('DT/MUL','TL','RS/AR','AM/D1R','D2R','SL/RR','SSG-EG','FB/ALG','PAN/AMS/PMS'); INV={c:p for p,c in enumerate(M.VOIES)}
def verifie(k):
    F,P,deb,i=M.convertir(k); T=i['battements']; z=np.load(M.D+'/journaux/%s%02d.npz'%(V,k)); J=collections.defaultdict(list); aut=collections.Counter()
    for b,q,v in z['a'].tolist(): J[max(b,0)].append((q,v))
    R=[0]*512; on=[0]*6; hi={}; fr=[0]*6
    for c in range(6): R[(256 if c>2 else 0)+0xB4+c%3]=0xC0
    av=[0]*6; mode=0; sf=[0]*3; I=[None]*6; TL=[None]*6; f=[0]*6; no=[0]*6; bad=collections.Counter(); ex=[]; n=notes=0; cent=0.
    nz=int(z['n']); T2=min(T+i['battements']-deb,nz-2) if i['boucle']>1 else T
    for t in range(T2):
        frappe=set()
        for q,v in J[t]:
            if q==0x28: c=(v&3)+(3 if v&4 else 0); on[c]=v>>4; v>>4 and not av[c] and frappe.add(c); av[c]=v>>4
            elif q==0x27: R[q]=v
            elif q&255>=0x30:
                R[q]=v; c=(3 if q>255 else 0)+(q&3)
                if q&0xFC==0xA0: fr[c]=R[q+4]<<8|v
            elif q>=0x10 and not 0x24<=q<=0x27 or q in(0x27,) and v&0xC0: aut['%03X=%02X'%(q,v)]+=1
            elif q in(6,11,12,13) or q in(8,9,10) and v&16 or q==7: aut['SSG %X=%02X'%(q,v)]+=1
        joue=set(); o=F[t if t<T else deb+(t-deb)%(T-deb)]; j=0
        while j<len(o):
            x=o[j]; c=INV.get(x&7)
            if 0x20<=x<0x30: d=o[j+1:j+31]; I[c]=d[0:4]+d[8:]; TL[c]=list(d[4:8]); j+=31
            elif 0x38<=x<0x3B: sf[x&3]=o[j+1]<<8|o[j+2]; j+=3
            elif x in(0xFA,0xFB): mode=x==0xFA; j+=1
            elif 0x30<=x<0x40: w=o[j+1]<<8|o[j+2]; f[c]=w&0x3FFF; w&0x8000 and not no[c] and joue.add(c); no[c]=1 if w&0x8000 else no[c]; j+=3
            elif 0x40<=x<0x50: no[c]=0; j+=1
            elif 0x90<=x<0xA0: c=INV[x&3|(o[j+1]&1)<<2]; TL[c][x>>2&3]=o[j+1]>>1; j+=2
            elif x==0xF9: j+=2
            else: j+=1
        for c in range(6):
            if bool(on[c])!=bool(no[c]): bad['touche tenue']+=1; len(ex)<4 and ex.append((t,c,'orig',on[c],'port',no[c]))
            if (c in joue)!=(c in frappe): bad['frappe']+=1; len(ex)<4 and ex.append((t,c,'frappe',c in frappe,c in joue))
            if not on[c]: continue
            n+=1; notes+=c in frappe; p=(256 if c>2 else 0)+c%3
            if I[c] is None: bad['muette']+=1; ex.append((t,c,'muette')); continue
            G=[[R[p+r+4*s] for s in range(4)] for r in(0x30,0x40,0x50,0x60,0x70,0x80,0x90)]+[[R[p+0xB0]&63],[R[p+0xB4]]]
            d=I[c]; H=[list(d[0:4]),TL[c],list(d[4:8]),list(d[8:12]),list(d[12:16]),list(d[16:20]),list(d[20:24]),[d[24]],[d[25]]]
            for m,a,b in zip(NOMS,G,H):
                a=[y&127 for y in a] if m=='TL' else a
                if a!=b: bad[m]+=1; len(ex)<4 and ex.append((t,c,m,a,b))
            if c==2 and bool(R[0x27]>>6)!=bool(mode): bad['mode special']+=1
            if c==2 and mode and R[0x27]>>6 and [M.frequence(R[0xAC+j]<<8|R[0xA8+j]) for j in range(3)]!=sf: bad['hauteurs speciales']+=1
            hz=lambda w,h:(w&2047)*h*2**((w>>11&7)-1)/2**20; a,b=hz(fr[c],M.FS98),hz(f[c],M.FSMD)
            if a and b: e=abs(1200*math.log2(b/a)); cent=max(cent,e if a>30 else 0); bad['hauteur > 25 centiemes']+=e>25 and a>30; e>25 and a>30 and len(ex)<4 and ex.append((t,c,round(a,1),round(b,1)))
    return '%2d : boucle a %d sur %d, controle jusqu a %d ; %d battements-voie, %d touches ; differents %s ; hauteur, ecart max %.1f centiemes ; %s %s'%(k,deb,T,T2,n,notes,{a:b for a,b in bad.items() if b} or 'AUCUN',cent,'',ex[:3])
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(6) as e:
        for r in e.map(verifie,range(15)): print(r[:700],flush=True)
