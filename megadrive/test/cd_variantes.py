"""cd_variantes.py : les ROM de variantes.py face a l'originale. Un processus par cas, en parallele.
Mega-CD actif ou non (cd_ de cd.h), 3000 images de partie identiques, scores relus de la memoire a pile (VIDE=1 : sans sauvegarde au depart)."""
import sys,os,subprocess,zipfile,glob,shutil
V=sys.argv[1] if len(sys.argv)>1 else ''
if len(sys.argv)>3:
    sys.path.insert(0,'test'); from gpgx import *; import zlib
    S=symboles('.'); a=S['etat']; sc=S['scores']; rom,mode,n=sys.argv[1:4]; j=Jeu(rom,mode.encode(),'var'+n)
    p=C.c_void_p(j.L.retro_get_memory_data(0)).value; j.L.retro_get_memory_size.restype=C.c_size_t; t=j.L.retro_get_memory_size(0)
    L=[(1234560+i*16,b'ESS',1) for i in range(20)]; b=b'KOT1'+b''.join(struct.pack('>I3sB',*x) for x in L); s=0x5A5A
    for v in b: s=((s<<1|s>>15)&0xFFFF)+v&0xFFFF
    if p and not os.environ.get('VIDE'):
        for k in (0,1024):
            for i,v in enumerate(b+struct.pack('>H',s)): C.memset(p+k+2*i+1,v,1)
    i=0
    while j.r(a+12)!=3 and i<300: j.presse('START'); i+=1
    relu=j.r32(sc)==1234560; actif=j.r8(S['cd_'])>>7; j.presse('START'); h=[]; i=0
    while not(j.r(a+12)==2 and j.r(a)>60) and i<2000: j.trames(); i+=1
    for k in range(3000):
        j.trames()
        if k%500==499: h.append('%d:%08x'%(j.r(a),zlib.crc32(bytes(j.ram)[:0xC000])))
    print('%-16s Mega-CD %d  memoire a pile %6d  scores relus %s  %s'%(n,actif,t,relu,' '.join(h))); raise SystemExit
os.makedirs('out/var',exist_ok=True); z=zipfile.ZipFile(V[:-4]+'_megasd_experimental.zip'); z.extractall('out/var'); m=glob.glob('out/var/*/*.md')[0].replace('\\','/'); e=V[:-4]+'_everdrive_pro.bin'
cas=[(V,'none','orig_sans'),(V,'auto','orig_auto'),(V,'sega/mega cd','orig_cd'),(e,'auto','everdrive_auto'),(e,'none','everdrive_none'),(m,'auto','megasd_auto'),(m,'sega/mega cd','megasd_cd')]
P=[subprocess.Popen([sys.executable,__file__,*c],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True) for c in cas]
for c,q in zip(cas,P): o=q.communicate()[0]; print(o.strip()[-600:] or c)
for c in cas: shutil.rmtree('test/gpgx/sys_var'+c[2],ignore_errors=True)
