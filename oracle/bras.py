"""bras.py REF : au premier ecart, compare les tableaux des objets a plusieurs morceaux (angles, historiques)"""
import sys
try: exec(compile(open('compare.py',encoding='utf8').read(),'compare.py','exec'))
except SystemExit: pass
e=Etat(ref[n]); print('image',n)
for nom_,q,ad,nb,larg in(('hang','e',0xD410,160,320),('pangle','e',0xDE10,32,64),('plist','e',0xE010,32,64)):
    for k in range(8):
        r=e.ws(ad+k*larg,nb,q); z=struct.unpack(f'>{nb}H',m.lire(nom_,larg,k*larg)); d=[i for i in range(nb) if r[i]!=z[i]]
        if d: print(nom_,k,len(d),'ecarts',[(i,r[i],z[i]) for i in d[:12]])
g=m.lire('segs',2048)
for k in range(8):
    r=e.ws(0x89C8+k*256,16) if k<4 else None
    if r: print(k,r[:8],seg(g[256*k:256*k+32])[:8])
