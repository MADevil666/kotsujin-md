"""cd_divers.py hasard GRAINE | reset | sans_c | panne : robustesse avec le Mega-CD"""
import sys,random; sys.path.insert(0,'test'); from gpgx import *
sc=sys.argv[1]; g=int(sys.argv[2]) if len(sys.argv)>2 else 0; S=symboles('.'); a=S['etat']; CD=len(sys.argv)<4 or sys.argv[3]!='sans'; j=Jeu('kotsujin.bin',CD,f'd{sc}{g}{CD}'); R=j.r; mode=lambda: R(a+12)
la=lambda: j.r8(S['cd_'])>>7
def titre(mx=4000):
    for i in range(mx):
        if mode()==7 and i%8<4: j.joy.add(3)
        else: j.joy.discard(3)
        j.trames()
        if mode()==3 and i>60: j.joy.clear(); return i
    return -1
if sc=='sans_c': j.joy.add(B['C']); j.trames(200); j.joy.clear(); print('C a l allumage : titre',titre(),'mega-cd',la())
else:
    i=titre(); print(sc,g,'titre',i,'mega-cd',la())
    if sc=='reset':
        for k in range(3): j.presse('START'); j.trames(400+77*k); x=(mode(),R(a)); j.L.retro_reset(); j.trames(5); print('  avant',x,'; apres reset : titre',titre(),'mega-cd',la())
        j.presse('START'); j.trames(500); print('  partie',mode(),R(a),la())
    if sc=='panne':
        j.presse('START'); j.trames(400); print('  avant',mode(),R(a),la()); T={l.split()[2]:int(l.split()[0],16) for l in open('out/sub/sub.sym') if len(l.split())==3}; sb=open('out/sub/sub.bin','rb').read()
        b=[x-0x4000-0x10000 for x in memoire_sub(sb[0x4000:0x4100])]; im=S['image']
        b=[x for x in b if C.cast(x+T['image'],C.POINTER(C.c_uint16))[0] in range(R(im)-2,R(im)+3)]; print('  memoires',len(b)); C.memset(b[0]+0x10000,0xFF,len(sb))
        for k in range(12): j.trames(100); print('  ',mode(),R(a),la(),end=';')
        i=titre(6000); print(); print('  retour au titre',i,'mega-cd',la()); j.presse('START'); j.trames(500); print('  partie sans lui',mode(),R(a),la())
    if sc=='hasard':
        r=random.Random(g); M=set(); mx=0; fige=0; vieux=None; N=set()
        for k in range(5000):
            j.joy.clear()
            for b,p in(('A',.7),('B',.03),('UP',.3),('DOWN',.3),('LEFT',.3),('RIGHT',.3),('START',.02)):
                if r.random()<p: j.joy.add(B[b])
            j.trames(6); M.add(mode()); N.add(R(a+40)); e=(mode(),R(a),j.r32(a+6)); fige=fige+1 if e==vieux and mode()in(0,2) else 0; vieux=e; mx=max(mx,fige)
        print('  modes',M,'niveaux',N,'immobile au plus',mx*6,'trames (pause ou CONTINUE), mega-cd',la(),'sprites perdus',R(a+14),'vues manquees',R(a+16))
