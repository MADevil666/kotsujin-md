"""perte.py NIV TARME TSUB [N] [dossier de jeu.elf] : ce que le VDP laisse vraiment tomber (table de 80, 20 sprites et 320 points par ligne), en points x lignes par image et en % d'images touchees, par categorie"""
import sys,struct,collections,md68
Z=sys.argv[:]; N=int(Z[4]) if len(Z)>4 else 700
if len(Z)>5: md68.R=Z[5]
sys.argv=['libre.py',Z[1],'rien','0','0']; s=open('libre.py',encoding='utf8').read(); exec(compile(s[:s.index("if A[2]=='empreinte'")],'l','exec'))
from unicorn import UC_HOOK_CODE
P32=lambda n:struct.unpack('>I',m.lire(n,4))[0]
F=dict(anime_balles='balles',anime_eclairs='eclairs',anime_segs='lasers',anime_tirs='tirs',anime_ennemis='ennemis',anime_debris='debris',regule='debris'); M=[]
for f,c in F.items():
    if f in m.sym: m.u.hook_add(UC_HOOK_CODE,lambda u,a,n,c:M.append((c,P32('satp'))),c,m.sym[f],m.sym[f])
pt=collections.Counter(); ims=collections.Counter(); tot=im=0; vu=None; chg=0
for n in range(N):
    m.u.mem_write(m.sym['jou']+26,bytes([6,3,int(Z[2]),int(Z[3])])); M.clear(); m.p16('aff_perdus',0); image(n)
    if n<120: continue
    im+=1; tot+=m.u16('aff_perdus'); a0=P32('sat'); fin=P32('satp'); k=(fin-a0)//8; B=[('vaisseau',a0)]+M+[('fin',fin)]; cc=[]
    for (c,a),(d,b) in zip(B,B[1:]): cc+=[c]*((b-a)//8)
    px=[0]*200; nb=[0]*200; C=collections.Counter()
    for i in range(k):
        y,t,at,x=struct.unpack('>hHHH',m.u.mem_read(a0+8*i,8)); w=8*((t>>10&3)+1); h=8*((t>>8&3)+1)
        for l in range(max(0,y-140),min(200,y-140+h)):
            if nb[l]>=20 or px[l]>=320: C[cc[i]]+=w
            else: C[cc[i]]+=max(0,px[l]+w-320)
            nb[l]+=1; px[l]+=w
    for c,v in C.items():
        if v: pt[c]+=v; ims[c]+=1
print(f"niv {NIV} arme {Z[2]}/{Z[3]} : pieces hors table {tot/im:.2f}/im | "+', '.join(f"{c} {v/im:.0f} pts, {100*ims[c]//im} % im" for c,v in pt.most_common()))
