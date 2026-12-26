"""simule.py NIV TARME TSUB [N] : gain attendu de chaque idee contre le clignotement, d'apres le journal des objets dessines"""
import sys,struct,collections,json,re
Z=sys.argv[:]; N=int(Z[4]) if len(Z)>4 else 1000
sys.argv=['libre.py',Z[1],'rien','0','0']; s=open('libre.py',encoding='utf8').read(); exec(compile(s[:s.index("if A[2]=='empreinte'")],'l','exec'))
J=json.load(open('../megadrive/gen/sprites.json')); d=open('../megadrive/src/jeu_donnees.c').read(); IMG=[[int(v) for v in x.split(',')[:6]] for x in re.findall(r'\{(.*?),VUES\+',d[d.index('IMG IM['):])]; base=J['base']; info=J['info']; O=J['ordre']
def pieces(x,y,num,v):
    q=IMG[num]; X=(x-(q[4]*128-32))>>6; Y=(y-(q[5]*32-32))>>6; e=base[num+1] if num+1<len(base) else len(info); L=info[min(base[num]+v,e-1)][2]
    return [(X+a,Y+b,l*8,h*8) for a,b,l,h in L if X+a+l*8>0 and X+a<224 and Y+b+h*8>0 and Y+b<200]
def cat(k):
    if k<13: return 'balle'
    if k<21: return 'debris'
    if k<28: return 'eclair'
    if k<31 or k in(317,318): return 'vaisseau'
    if k<36: return 'etoile'
    if 38+18<=k<=38+20: return 'laser'
    if k==38+0x15: return 'tete'
    if k==38+0x20: return 'fumee'
    if 38<=k<85: return 'tir'
    return 'ennemi'
def etat(L):
    n=len(L); px=[0]*200; nb=[0]*200
    for x,y,w,h in L:
        for l in range(max(0,y),min(200,y+h)): px[l]+=w; nb[l]+=1
    return n>80,max(px)>320 or max(nb)>20,n
V=['actuel','boss en plan','+ lasers /2','+ lasers /4','+ sans fumee','+ sans debris']; R={v:[0,0,0] for v in V}; im=0; gros=collections.Counter()
for n in range(N):
    m.u.mem_write(m.sym['jou']+26,bytes([6,3,int(Z[2]),int(Z[3])])); image(n)
    if n<120: continue
    im+=1; k=m.u16('njrn'); b=m.lire('journal',8*k); Q=[]
    for i in range(k):
        x,y,num,v=struct.unpack('>hhHH',b[8*i:8*i+8]); c=cat(num)
        if c!='etoile':
            p=pieces(x,y,num,v)
            if p: Q.append((c,p,(x-(IMG[num][4]*128-32)>>6&7,y-(IMG[num][5]*32-32)>>6&7),num))
    def tot(f): return [p for q in Q if f(q) for p in q[1]]
    r=[tot(lambda q:1)]
    E=[q for q in Q if q[0]=='ennemi']; g=max(E,key=lambda q:sum(w*h for _,_,w,h in q[1]),default=None); idm=[q for q in E if g and q[2]==g[2]]; sauf=lambda q:not any(q is z for z in idm)
    if g and len(g[1])>=3: gros[O[g[3]]]+=1
    else: sauf=lambda q:1
    r.append(tot(sauf)); las=[q for q in Q if q[0]=='laser']; a2={id(q) for q in las[1::2]}; a4={id(q) for i,q in enumerate(las) if i%4}
    r.append(tot(lambda q:sauf(q) and id(q) not in a2)); r.append(tot(lambda q:sauf(q) and id(q) not in a4)); r.append(tot(lambda q:sauf(q) and id(q) not in a4 and q[0]!='fumee')); r.append(tot(lambda q:sauf(q) and id(q) not in a4 and q[0] not in('fumee','debris')))
    for v,l in zip(V,r): t,li,c=etat(l); R[v][0]+=t; R[v][1]+=li; R[v][2]+=c
print(f"niv {NIV} arme {Z[2]} sec {Z[3]} : "+' | '.join(f"{v} T{100*a//im} L{100*b//im} n{c//im}" for v,(a,b,c) in R.items()),dict(gros.most_common(4)))
