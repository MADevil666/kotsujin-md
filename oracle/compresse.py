"""compresse.py : fichiers de ref/ en xz (l'ancien format zlib ou non compresse se lit toujours).
python compresse.py [PROCESSUS] : convertit les anciens fichiers de ref/ ; chacun n'est remplace qu'apres relecture du nouveau et comparaison du contenu."""
import pickle,lzma,zlib,os,sys
XZ=b'\xfd7zXZ\0'
def paquet(b): return lzma.compress(b,preset=1)
def depaquet(z): return lzma.decompress(z) if z[:6]==XZ else zlib.decompress(z)
def charge(f):
    b=open(f,'rb').read(); return pickle.loads(lzma.decompress(b) if b[:6]==XZ else b)
def range_(o,f): open(f,'wb').write(paquet(pickle.dumps(o)))
def convertit(f):
    a=open(f,'rb').read(); t=f+'.tmp'; s=os.stat(f)
    if a[:6]==XZ: return f,len(a),len(a),'deja fait'
    try:
        if os.path.basename(f).startswith(('dessins_','rangees_')):
            open(t,'wb').write(paquet(a)); bon=lzma.decompress(open(t,'rb').read())==a
        else:
            d=pickle.loads(a)
            if all(z[:6]==XZ for z in d['z']): return f,len(a),len(a),'deja fait'
            pickle.dump({**d,'z':[paquet(depaquet(z)) for z in d['z']]},open(t,'wb')); n=pickle.load(open(t,'rb'))
            bon=list(n)==list(d) and all(n[k]==d[k] for k in d if k!='z') and len(n['z'])==len(d['z']) and all(depaquet(x)==depaquet(y) for x,y in zip(n['z'],d['z']))
        if not bon: os.remove(t); return f,len(a),len(a),'DIFFERENT, garde tel quel'
        k=os.path.getsize(t); os.utime(t,ns=(s.st_atime_ns,s.st_mtime_ns)); os.replace(t,f); return f,len(a),k,'ok'
    except Exception as e:
        if os.path.exists(t): os.remove(t)
        return f,len(a),len(a),'ERREUR '+repr(e)
if __name__=='__main__':
    import glob,collections
    from multiprocessing import Pool
    L=sorted(glob.glob('ref/*.pkl'),key=os.path.getsize,reverse=True); C=collections.Counter(); A=B=0
    with Pool(int(sys.argv[1]) if len(sys.argv)>1 else 8) as p:
        for f,a,b,e in p.imap_unordered(convertit,L):
            A+=a; B+=b; C[e.split()[0]]+=1
            if e not in('ok','deja fait'): print(f,e)
    print(dict(C),f'{A/2**20:.0f} -> {B/2**20:.0f} Mo')
