import sys,struct,io,contextlib,collections,re
nom,A,B=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); sys.argv=['compare.py',nom,str(B)]
S=open('compare.py',encoding='utf8').read(); x="m.appel('jeu_image'); m.appel('jeu_anime')"; assert x in S
c=collections.Counter(); mx=collections.Counter(); vues=collections.Counter(); hist=collections.Counter()
def ap(m,n):
    if n<A or n%5: return
    p=struct.unpack('>I',m.lire('balact',4))[0]; k=collections.Counter()
    while p and sum(k.values())<200:
        d=m.u.mem_read(p,18); t=struct.unpack('>H',d[12:14])[0]; k[t]+=1; vues[t,d[5]]+=1; p=struct.unpack('>I',d[14:18])[0]
    c.update(k); hist[m.lire('f1709',1)[0]]+=1
    for t in k: mx[t]=max(mx[t],k[t])
o=io.StringIO()
with contextlib.redirect_stdout(o):
    try: exec(compile(S.replace(x,x+"; AP(m,n)"),'c','exec'),{'__name__':'__main__','AP':ap})
    except SystemExit: pass
print(nom,A,B,'total par type',dict(c),'max',dict(mx),'f1709',dict(hist)); print(' vues',dict(vues))
