import sys; from sim_jingle import *
a=sys.argv; z,t0=essai(int(a[1]),int(a[2]),int(a[3]),float(a[4]),float(a[5])); R={}; L=[x for x in z.log if x[1]!='p']; ad=(0,0)
for i,(t,g,p,v,pc) in enumerate(L[:-1]):
    if g=='a': ad=(p,v); ta=t; continue
    if ad[1]<0x28 or ad[1] in(0x2A,0x2B): continue
    d=(L[i+1][0]-t)*15/7; e=(t-ta)*15/7; k=(hex(ad[1]&0xF0) if ad[1]>=0x30 else '0x28',hex(pc),'apres' if t>t0 else 'avant'); q=R.setdefault(k,[0,999,999,None]); q[0]+=1; q[1]=min(q[1],round(e))
    if d<q[2]: q[2]=round(d); q[3]=hex(L[i+1][4])
for k,q in sorted(R.items(),key=lambda x:x[1][2])[:26]: print(k,'fois %d adresse->donnee %d, donnee->suite %d (par %s)'%tuple(q))
