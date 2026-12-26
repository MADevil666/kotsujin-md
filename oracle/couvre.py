"""couvre.py REF N : rejoue l'original et note les blocs de code executes -> couv/REF.txt (adresses). bilan : couvre.py bilan -> parties de l'original jamais executees par les references"""
import sys,os,re,pickle,time,glob,bisect
os.makedirs('couv',exist_ok=True)
if sys.argv[1]!='bilan':
    from pc98 import *
    k,N=sys.argv[1],int(sys.argv[2]); p=PC98(); p.reprend(pickle.load(open(f'etats/{k}.pkl','rb'))); B={}; t=time.time()
    p.u.hook_add(UC_HOOK_BLOCK,lambda u,a,n,d:B.__setitem__(a,n))
    p.images(lambda s,n:n<N and not s.rb(0x170B)&0x7F,float(os.environ.get('MAX',50)),0xBADF if k=='niv0' else 0x956)
    open(f'couv/{k}.txt','w').write('\n'.join(f'{a-BASE:x} {n}' for a,n in sorted(B.items()) if 0<=a-BASE<65536)); print(k,p.n,'images',len(B),'blocs %.0fs'%(time.time()-t),'pos',p.rw(0x1702))
else:
    f=open('../extraction/desassemblage/cotsujin.asm'); I=[]; F={}; lab=''
    for l in f:
        m=re.match(r'([FL])_([0-9a-f]{4}):',l)
        if m: lab=m[0][:-1] if m[1]=='F' else lab; continue
        m=re.match(r'  ([0-9a-f]{4})  ([0-9a-f]+) +(\w.*)',l)
        if m and not l[8:].startswith('db '): a=int(m[1],16); I.append((a,len(m[2])//2,m[3].strip())); F[a]=lab
    vu=bytearray(65536); src=[p for p in sorted(glob.glob('couv/*.txt')) if len(sys.argv)<3 or os.path.basename(p)[:-4] in sys.argv[2:]]
    for p in src:
        for l in open(p): a,n=l.split(); a=int(a,16); vu[a:a+int(n)]=b'\1'*int(n)
    A0,A1=0x956,0xB400; zone=[i for i in I if A0<=i[0]<A1]; ex=sum(vu[a] for a,_,_ in zone); print(len(src),'references ;',ex,'instructions executees sur',len(zone)); out=open('jamais.txt','w'); bl=[]
    for i in zone:
        if vu[i[0]]: continue
        if bl and bl[-1][-1][0]+bl[-1][-1][1]==i[0]: bl[-1].append(i)
        else: bl.append([i])
    for b in bl: out.write(f'--- {b[0][0]:04x}..{b[-1][0]:04x} dans {F[b[0][0]]} ({len(b)})\n'+''.join(f'  {a:04x}  {t}\n' for a,_,t in b))
    print(len(bl),'morceaux jamais executes ->','jamais.txt'); print(' '.join(f'{b[0][0]:04x}({len(b)})' for b in bl))
