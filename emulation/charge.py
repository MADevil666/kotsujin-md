"""charge.py [port] [secondes] [saut] : joue les demos de l'original et releve, image par image, tous les objets dessines
(point d'arret 3FC5, routine de dessin). Estime la charge Megadrive : sprites materiels (32x32 au plus) et points par ligne.
Majorant : boite entiere de chaque image, sans enlever les cases vides. Sortie : releve_PORT.json"""
import sys,time,json,struct
from lancer import demarre
port=int(sys.argv[1]) if len(sys.argv)>1 else 6241; duree=float(sys.argv[2]) if len(sys.argv)>2 else 50; saut=float(sys.argv[3]) if len(sys.argv)>3 else 20
p,e=demarre(port)
def attend(ms=3000):
    r=e.cmd(f'waitbreak {ms}'); return r.startswith('hit') and r.split()[1]
try:
    e.cmd('nowait 1'); cs=None; t=time.time()
    while cs is None and time.time()-t<25:
        time.sleep(.02); c=e.regs()['cs']
        if e.lmemseg(c,0x100,8)==bytes.fromhex('0e17bc52ff8bdcc1'): cs=c
    print('CS %04x'%cs); time.sleep(saut); images=[]; t=time.time(); debut='%04x:0ed5'%cs
    while time.time()-t<duree:
        e.cmd('bp add %x ed5'%cs); h=attend()
        if not h: e.cmd('bp clear'); e.cmd('resume'); continue
        niv,=struct.unpack('<H',e.lmemseg(cs,0xfb29,2)); dem=e.lmemseg(cs,0x1702,2)
        e.cmd('bp add %x 3fc5'%cs); L=[]
        while True:
            e.cmd('resume'); h=attend()
            if not h or h==debut: break
            r=e.regs(); w,hh=struct.unpack('<HH',e.lmemseg(r['ds'],r['si'],4)); x,y=struct.unpack('<hh',e.lmemseg(r['ss'],r['bp'],4))
            L.append((x,y,w*8,hh,int.from_bytes(e.lmemseg(r['ss'],r['sp'],2),'little')))
        e.cmd('bp clear'); e.cmd('resume'); images.append(dict(niveau=niv,pos=int.from_bytes(dem,'little'),objets=L)); time.sleep(.12)
    json.dump(images,open(f'releve_{port}.json','w'))
finally: p.kill()
def bilan(im):
    n=0; lig=[0]*200; vis=0
    for x,y,w,h,_ in im['objets']:
        mw=w/2; X=x/64-mw/2; Y=y/64-h/2
        if X>=224 or X+mw<=0 or Y>=200 or Y+h<=0: continue
        vis+=1; n+=-(-int(mw)//32)*-(-h//32)
        for l in range(max(0,int(Y)),min(200,int(Y+h))): lig[l]+=mw
    return n,max(lig),sum(v>320 for v in lig),vis
B=[(im['niveau'],)+bilan(im) for im in images]; print(len(B),'images relevees')
for nv in sorted({b[0] for b in B}):
    b=[x for x in B if x[0]==nv]; q=lambda i,f:sorted(x[i] for x in b)[min(len(b)-1,int(f*len(b)))]
    print(f'niveau {nv}: {len(b)} images ; objets visibles mediane {q(4,.5)} max {q(4,1)} ; sprites MD mediane {q(1,.5)} 95e centile {q(1,.95)} max {q(1,1)} ; pts/ligne max mediane {q(2,.5):.0f} 95e {q(2,.95):.0f} ; lignes >320 95e {q(3,.95)}')
