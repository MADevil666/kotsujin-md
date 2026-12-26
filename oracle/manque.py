"""manque.py REF DEBUT NB : morceaux de sprites absents de l'ecran, par table pleine ou par ligne pleine (320 points, 20 sprites), et combien d'images de suite un meme ennemi reste absent"""
import sys,collections,struct
A=sys.argv[:]; sys.argv=[A[0],A[1],A[2]]; D0=int(A[2]); NB=int(A[3]); R=collections.Counter(); H=collections.Counter()
src=open('compare.py',encoding='utf8').read(); i=src.index("    for n in range(N):\n")
def ecran(T):
    """(nombre de sprites, liste des sprites dont la moitie des lignes au moins manque)"""
    px=collections.Counter(); nb=collections.Counter(); cach=[]
    for k in range(len(T)//8):
        y,t,a,x=struct.unpack('>HHHH',T[8*k:8*k+8]); w=8*((t>>10&3)+1); h=8*((t>>8&3)+1); v=0
        for l in range(max(y,128),min(y+h,328)):
            if px[l]+w<=320 and nb[l]<20: v+=1
            px[l]+=w; nb[l]+=1
        if v*2<min(y+h,328)-max(y,128): cach.append(k)
    return cach,max(px.values(),default=0)
src=src[:i]+"""    from unicorn import UC_HOOK_CODE
    lim=[0]; a_=m.sym['anime_debris']; m.u.hook_add(UC_HOOK_CODE,lambda u,x,n,d:lim[0] or lim.__setitem__(0,(P32(m,'satp')-P32(m,'sat'))//8),None,a_,a_+1); G=[]; serie=0
    for n in range(D0+NB):
        lim[0]=0
        m.p8('touche',trace[n]); m.appel('jeu_image'); m.p16('aff_perdus',0); m.appel('jeu_anime')
        if n<D0: continue
        k=(P32(m,'satp')-P32(m,'sat'))//8; T=bytes(m.u.mem_read(P32(m,'sat'),8*k)); c,mx=ecran(T); p=m.u16('aff_perdus'); R['images']+=1; R['hors debris']+=sum(z<(lim[0] or 99) for z in c); R['im hors debris']+=any(z<(lim[0] or 99) for z in c); G.append((p>0 or any(z<(lim[0] or 99) for z in c),m.lire('tour_g',1)[0],P32(m,'tour_d'))); R['pieces']+=k+p; R['table']+=p; R['ligne']+=len(c)
        R['im table']+=p>0; R['im ligne']+=len(c)>0; R['im ligne sans table']+=len(c)>0 and p==0; H[min(k//10*10,80)]+=len(c)>0
"""
exec(compile(src,'c','exec')); f=R['images']; q=R['pieces']
print(f"{nom} {D0}: images avec manque : table {100*R['im table']/f:.0f} %, ligne {100*R['im ligne']/f:.0f} % (dont table non pleine {100*R['im ligne sans table']/f:.0f} %) ; morceaux absents : table {100*R['table']/q:.1f} %, ligne {100*R['ligne']/q:.1f} % ; images a ligne pleine par nombre de sprites {dict(sorted(H.items()))}")

v=[(a,b) for a,b in zip(G,G[1:]) if a[0] and b[0]]; print(f"   table ou ligne pleine deux images de suite : {len(v)} fois, point de depart different {sum(a[1:]!=b[1:] for a,b in v)} fois ; ligne pleine : {R['hors debris']} morceaux sur {R['ligne']} ne sont pas des debris, sur {R['im hors debris']} images")
