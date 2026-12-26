"""sprites.py NIV TARME TSUB [N] : portage seul, arme a pleine puissance ; sprites et largeur par categorie, images ou la table (80) ou une ligne (20 sprites, 320 points) deborde"""
import sys,struct,collections
Z=sys.argv[:]; N=int(Z[4]) if len(Z)>4 else 1500
sys.argv=['libre.py',Z[1],'rien','0','0']; s=open('libre.py',encoding='utf8').read(); exec(compile(s[:s.index("if A[2]=='empreinte'")],'l','exec'))
from unicorn import UC_HOOK_CODE
P32=lambda n:struct.unpack('>I',m.lire(n,4))[0]; J=m.sym['jou']; TA,TS=int(Z[2]),int(Z[3])
F=['aff_debut','anime_balles','anime_eclairs','anime_segs','anime_tirs','anime_ennemis','anime_debris','anime_etoiles']; NOM=dict(zip(F,['','balles','explosions?','lasers','tirs','ennemis','debris',''])); M=[]
for f in F: m.u.hook_add(UC_HOOK_CODE,lambda u,a,n,f:M.append((f,P32('satp'))),f,m.sym[f],m.sym[f])
T=collections.Counter(); MX=collections.Counter(); D=collections.Counter(); im=0; per=0
for n in range(N):
    m.u.mem_write(J+26,bytes([6,3,TA,TS]))
    M.clear(); m.p16('aff_perdus',0); image(n)
    if n<120: continue
    im+=1; per+=m.u16('aff_perdus'); a0=P32('sat'); M.append(('fin',P32('satp'))); C=collections.Counter(); prev='vaisseau'; p0=a0
    for f,p in M:
        if f=='aff_debut': continue
        C[prev]+=(p-p0)//8; p0=p; prev=NOM.get(f,f) or 'x'
        if f=='anime_segs': prev='lasers'
    k=(P32('satp')-a0)//8; S=[struct.unpack('>hHHH',m.u.mem_read(a0+8*i,8)) for i in range(k)]; px=[0]*232; nb=[0]*232
    for y,t,at,x in S:
        w=8*((t>>10&3)+1); h=8*((t>>8&3)+1)
        for l in range(max(0,y-140),min(200,y-140+h)): px[l]+=w; nb[l]+=1
    lig=sum(px[l]>320 or nb[l]>20 for l in range(200)); D['table']+=m.u16('aff_perdus')>0; D['ligne']+=lig>0; D['l20']+=max(nb)>20; D['l320']+=max(px)>320; D['nl']+=lig
    for c,v in C.items(): T[c]+=v; MX[c]=max(MX[c],v)
print(f"niv {NIV} arme {TA} sec {TS} : table {100*D['table']//im} % (perdus/im {per/im:.1f}) ligne {100*D['ligne']//im} % (20: {100*D['l20']//im}, 320: {100*D['l320']//im}, lignes/im {D['nl']/im:.1f}) | "+', '.join(f"{c} {v/im:.1f}/{MX[c]}" for c,v in T.most_common()))
