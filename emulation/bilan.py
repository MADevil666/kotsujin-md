"""bilan.py releve_*.json : charge Megadrive par categorie (adresse de retour dans la boucle d'affichage 0EB3-1258)."""
import json,sys,glob
CAT={0x100c:'etoiles',0x1343:'ennemis',0x1382:'ennemis',0x107d:'tirs ennemis?',0x10d2:'effets b7a5',0x1104:'tirs joueur',0x1175:'effets b40c',0x11c6:'explosions',0x1201:'texte',0xf73:'panneau'}
T={}
for f in sys.argv[1:]:
    for im in json.load(open(f)): T[(im['niveau'],im['pos'],len(im['objets']))]=im
def q(v,f): v=sorted(v); return v[min(len(v)-1,int(f*len(v)))]
for nv in sorted({k[0] for k in T}):
    N=[];P=[];S=[];C={}
    for k,im in T.items():
        if k[0]!=nv: continue
        n=0; lig=[0]*200; c={}
        for x,y,w,h,r in im['objets']:
            mw=w//2; X=x/64-mw/2; Y=y/64-h/2; a=CAT.get(r,'%04x'%r)
            if a=='panneau' or X>=224 or X+mw<=0 or Y>=200 or Y+h<=0: continue
            s=-(-mw//32)*-(-h//32); c[a]=c.get(a,0)+s
            if a=='etoiles': continue
            n+=s
            for l in range(max(0,int(Y)),min(200,int(Y+h))): lig[l]+=mw
        N.append(n);P.append(max(lig));S.append(sum(v>320 for v in lig))
        for a in c: C.setdefault(a,[]).append(c[a])
    print(f'niveau {nv}: {len(N)} images, positions {min(k[1] for k in T if k[0]==nv)}-{max(k[1] for k in T if k[0]==nv)} ; hors etoiles : sprites mediane {q(N,.5)} 90e {q(N,.9)} 95e {q(N,.95)} max {max(N)} ; au-dela de 80 : {100*sum(n>80 for n in N)//len(N)} % ; pts/ligne 95e {q(P,.95)} ; images avec ligne >320 : {100*sum(s>0 for s in S)//len(S)} %')
    print('   maximum par categorie :',{a:(q(v,.5),max(v)) for a,v in C.items()})
