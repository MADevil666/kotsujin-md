"""scripts.py : parcourt les scripts de tous les niveaux (fiches atteignables depuis ENEMYAPP) -> instructions, morts et indicateurs vraiment utilises ; ceux que les references n'ont jamais executes sont signales"""
import sys,struct,collections,os
sys.path.insert(0,'../extraction'); from images import J
W=lambda b,o:struct.unpack_from('<H',b,o)[0]; S=lambda b,o:struct.unpack_from('<h',b,o)[0]
LON={0x81:2,0x82:2,0x83:12,0x84:1,0x87:1,0x8A:2,0x8B:2,0x90:2,0x91:2,0x92:6,0x93:4,0x94:12,0x97:4,0x98:2,0x99:2,0x9A:2,0x9B:2,0x9C:1,0x9D:2,0x9E:1,0x9F:2,0xA0:12,0xA1:12,0xA2:12,0xA3:12,0xA4:4,0xA5:4,0xA6:2,0xA7:2,0xA8:2,0xAB:1,0xAC:5,0xAE:12,0xAF:1,0xB5:1,0xC4:2,0xC5:2,0xC7:2,0xC8:6,0xCA:2,0xCC:16,0xCD:6}
b=open('../sourcepc98/COTSUJIN.COM','rb').read(); TAB={0x80+i:W(b,0x4B34+2*i) for i in range(0x50)}
vu=bytearray(65536)
for p in os.listdir('couv'):
    for l in open('couv/'+p): a,n=l.split(); a=int(a,16); vu[a:a+int(n)]=b'\1'*int(n)
OP=collections.defaultdict(collections.Counter); MO=collections.defaultdict(collections.Counter); F1=collections.defaultdict(set); EXT=collections.defaultdict(set)
for n in range(8):
    D=open(f'{J}/ENEMYDAT.00{n}','rb').read()[2:]; A=open(f'{J}/ENEMYAPP.00{n}','rb').read(); na=W(A,0); A=A[2:]; todo=[]; fait=set(); lus=set()
    for i in range(na):
        f=S(A,12*i+10)
        if f>=0: todo.append(f)
    def fiche(f): 
        if f*28+28<=len(D): todo.append(f)
    while todo:
        f=todo.pop()
        if f in fait or f*28+28>len(D): continue
        fait.add(f); o=f*28; F1[W(D,o+12)&0x26 or 0].add((n,f)); m,v=W(D,o+0x18),W(D,o+0x1A); MO[m][n]+=1; EXT[D[o+6]].add((n,f))
        if m==1 and v&255 not in(0,255): MO['1 angle fixe'][n]+=1
        if m in(2,6,8): fiche(v)
        if m==4: fiche(v)
        if D[o+7]>=0x80: OP[D[o+7]][n]+=1
        P=[W(D,o+10)]
        while P:
            q=P.pop()
            while q not in lus and q<len(D):
                lus.add(q); c=D[q]; q+=1
                if c<0x80: continue
                OP[c][n]+=1
                if '%02x'%c in sys.argv[1:] and OP[c][n]<4: print(n,'fiche',f,'en %04x'%q,D[W(D,o+10):W(D,o+10)+16].hex(' '),'...',D[max(0,q-20):q+6].hex(' '))
                if c in(0xA0,0xA1,0xA2,0xA3,0xA8,0xCC,0x94): fiche(W(D,q))
                if c==0x81: q=q+S(D,q); q&=65535; continue
                if c in(0x9D,0x9F,0x9A,0x9B): P.append((q+S(D,q))&65535)
                if c==0x97: P.append((q+S(D,q+2))&65535)
                if c in(0xA8,0xA9,0xAA): break
                q+=LON.get(c,0)
    print('niveau',n,len(fait),'fiches atteintes')
print('instructions utilisees jamais executees :'); 
for c in sorted(OP):
    if c in TAB and not vu[TAB[c]]: print('  %02x (%04x)'%(c,TAB[c]),dict(OP[c]))
print('instructions inconnues :',[('%02x'%c,dict(OP[c])) for c in OP if TAB.get(c,0)<0x1000 or c>0xCD]); print('morts :',{k:dict(v) for k,v in MO.items()}); print('octet 6 :',{hex(k):len(v) for k,v in EXT.items()}); print('segments f1&26 :',{hex(k):sorted(v)[:12] for k,v in F1.items() if k})
