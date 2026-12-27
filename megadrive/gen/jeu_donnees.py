"""jeu_donnees.py : tables de la logique (images, apparitions, scripts, armes) -> src/jeu_donnees.c et src/images.h ; ordre des images dans gen/ordre.json"""
import os,re,sys,struct,json
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); X=os.path.join(R,'..','extraction'); G=os.path.join(X,'data','graphics'); J=os.path.join(X,'data','game'); S=os.path.join(R,'..','sourcepc98')
com=open(os.path.join(S,'COTSUJIN.COM'),'rb').read(); c=lambda a,n:com[a-256:a-256+n]
T=json.load(open(os.path.join(R,'..','oracle','ref','images.json'))); F={f.lower():f for f in os.listdir(G)}
def lis(n):   # un fichier pose a cote de l'archive passe avant elle, comme dans le jeu
    a=os.path.join(S,n); return open(a if os.path.exists(a) else os.path.join(J,n),'rb').read()
ordre=T['balles']+T['debris']+T['eclairs']+[T['vaisseau'],T['mort']]+T['etoiles']+T['cadre']; BASE=len(ordre); vus=set()
for n in [x for x in T['tirs']+T['motifs80']]+sorted(F):
    if n.lower() not in vus and n.lower() not in ordre: ordre.append(n.lower()); 
    vus.add(n.lower())
ordre+=['paire.0','paire.1','paire.2']+['rayon.%d'%k for k in range(1,9)]   # lasers bleus par deux (gen/sprites.py), pas dans l'original
num={}
for i,n in enumerate(ordre): num.setdefault(n.lower(),i)
BVUE=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sprites.json')))['base']   # premiere vue de chaque image (gen/sprites.py)
INFO=json.load(open(os.path.join(R,'gen','sprites.json')))['info']
def DED(i,nv):   # fx,gx,fy,gy : positions ou toutes les pieces de toutes les vues passent les tests de bord de affiche_a.s
    L=[q for v in range(BVUE[i],BVUE[i+1] if i+1<len(BVUE) else len(INFO)) for q in INFO[v][2]]
    if not L: return '0,0,0,0'
    X=[q[0] for q in L]; Y=[q[1] for q in L]; return f'{31+min(X)},{max(0,255+min(X)-max(X))},{31+min(Y)},{max(0,231+min(Y)-max(Y))}'
def S16(v): v&=65535; return v-65536 if v>32767 else v
def CXY(i,nv,l,h):
    fx,gx,fy,gy=map(int,DED(i,nv).split(',')); assert max(gx+abs(fx),gy+abs(fy))<450; return f'{S16((l<<7)-32-S16(fx)*64)},{S16((h<<5)-32-S16(fy)*64)}'
PIECES_=[tuple(map(int,x)) for x in re.findall(r'\{(-?\d+),(-?\d+),(-?\d+),(-?\d+),0\}',open(os.path.join(R,'src','sprites_d.c')).read())]
VUES_=[tuple(map(int,x)) for x in re.findall(r'\{&PIECES\[(\d+)\],(\d+),(\d+)\}',open(os.path.join(R,'src','sprites_d.c')).read())]
CODES={}; TABLE=[]; VA=['/* genere par gen/jeu_donnees.py : une routine par vue. a4 = table des sprites, d7 = places restantes, a1 = temps, d0 = attribut, d1, d2 = position (+fx, +fy) */']
def aj(v,r):   # v ajoute a r au plus court
    v=S16(v)
    return '' if v==0 else f' addq.w #{v},{r}\n' if 0<v<9 else f' subq.w #{-v},{r}\n' if -9<v<0 else f' addi.w #{v},{r}\n'
def routine(v,fx,fy):
    p0,b4,n=VUES_[v]; k=(v,fx,fy)
    if k in CODES: return CODES[k]
    nom=CODES[k]=f'cv{len(CODES)}'
    if not n: VA.append(f'{nom}: rts'); return nom
    L=f'vl{len(CODES)-1}'; VA.append(f'{L}: jmp vlent')   # un relais devant chaque routine : branchements courts
    t=f'{nom}: '+('tst.w d7\n beq.s '+L if n==1 else f'cmpi.w #{n},d7\n bcs.s {L}')+f'\n move.w (bl_c+{b4}).w,d4\n beq.s {L}\n move.w a1,(bl_c+{b4+2}).w\n add.w d4,d0\n'+(f' subq.w #{n},d7\n' if n<9 else f' subi.w #{n},d7\n'); X,Y,T=S16(fx),S16(fy),0
    for y,tu,x,ta in PIECES_[p0:p0+n]:
        t+=aj(y-Y,'d2')+' move.w d2,(a4)+\n'+f' move.b #{ta},(a4)+\n addq.l #1,a4\n'+aj(tu-T,'d0')+' move.w d0,(a4)+\n'+aj(x-X,'d1')+' move.w d1,(a4)+\n'; X,Y,T=x,y,tu
    VA.append(t+' rts'); return nom
def NCODE(i,nv):
    fx,gx,fy,gy=map(int,DED(i,nv).split(',')); r=len(TABLE); TABLE.extend(routine(BVUE[i]+min(v,nv),fx,fy) for v in range(18)); return r
import re; FOND=re.compile(r'(mono_?[mlr]*|tatemono|senkan_?\.00\d|tekkotu\.00\d|kabe\.000|kumo\.000|iwa_?_?_?\.(dai|00\d)|bill\d?_[lmr]\.00\d|hikari\.0(05|06|09|10)|kankyou|ark\.hon)$')   # decor fait d'ennemis : passe derriere les tirs meme ecran charge (anim_fond)
O=['#include "sprites.h"','extern void anim_fond(void),tic_0(void),tic_2(void),tic_4(void),tic_8(void),tic_10(void),anim_0(void),anim_2(void),anim_4(void),anim_6(void),anim_8(void),anim_10(void),anim_12(void),anim_14(void),anim_16(void),anim_bout(void),anim_gros(void),anim_moy(void),anim_moy2(void),anim_ray(void),anim_corps(void),anim_volet(void); extern void (*const CODE_VUES[])(void);','const IMG IM[]={']
for i,n in enumerate(ordre):
    if n.startswith(('paire.','rayon.')): w,h,a,b,cw,ch,ty,nv,per,l=64,32,0,0,512,512,7,15,8,8
    else: d=open(os.path.join(G,F[n.lower()]),'rb').read(16); w,h,a,b,cw,ch,ty,nv,per,ma=struct.unpack('<HHhhhhBBBB',d); l=w>>3; l+=l&1
    O.append(f' {{{a},{b},{cw},{ch},{l},{h},{ty*2},{max(per,8)},{nv},{int(max(cw,ch)>=0x1000 or max(abs(a),abs(b))>0x400)},{i},{(l<<7)-32},{(h<<5)-32},{l*4+47},{l*4+47+272},{h+47},{h+47+200},VUES+{BVUE[i]},{DED(i,nv)},{CXY(i,nv,l,h)},{'anim_bout' if n in('baku.004','baku.005') else 'anim_gros' if n=='baku.003' else 'anim_moy' if n=='baku.001' else 'anim_moy2' if n=='baku.002' else 'anim_ray' if n=='laser.002' else 'anim_corps' if n in('promessa.bdy','promessa.bd1') else 'anim_volet' if n in('tekkotu.040','tekkotu.041','tekkotu.042','tekkotu.043','tekkotu.044','corony.wak') else 'anim_fond' if FOND.match(n) and ty==0 else f'anim_{ty*2}'},CODE_VUES+{NCODE(i,nv)},tic_{ty*2 if ty*2 in(2,4,8,10) else 0}}}, /* {n} */')
O.append('};'); VA.append(' .align 2\n .globl CODE_VUES\nCODE_VUES:'); VA.extend(' .long '+x for x in TABLE); open(os.path.join(R,'src','vues_a.s'),'w',newline='\n').write('\n'.join(VA)+'\n'); print(len(CODES),'routines de vues'); 
ETO_AY=(struct.unpack('<HH',open(os.path.join(G,F[ordre[31].lower()]),'rb').read(4))[1]<<5)-32; assert ETO_AY%32==0
L=[]
for k in range(400):   # etoiles, par demi-ligne (y>>5) : 199-ligne, case, rang (y&7)<<6 ; bit 15 : au bord
    y=(k*32-ETO_AY)>>6; L+=[199-(k>>1),(y&0xF8)<<3,(y&7)<<6 if 0<=y<197 else 0x8000,0]
O.append('const U16 ETO_Y[1600]={'+','.join(map(str,L))+'};'); O.append('const IMG *const IMT[47]={'+','.join(f'&IM[{num[n]}]' for n in T['tirs'])+'};')
O.append('const S16 BOITE_T[47][4]={'+','.join('{%d,%d,%d,%d}'%(a-cw,2*cw,b-ch,2*ch) for a,b,cw,ch in (struct.unpack('<4x4h',open(os.path.join(G,F[n.lower()]),'rb').read(12)) for n in T['tirs']))+'};')   # boites des tirs, lues par boites_tirs_a
hx=lambda v:','.join(str(x) for x in v)
O.append('const S16 TRIG[256]={'+hx(struct.unpack('<256h',c(0xD78E,512)))+'};')
m=open(os.path.join(J,'MVTBL_1K.DAT'),'rb').read(); O.append('const S16 MVT[2048]={'+hx(struct.unpack('<2048h',m[:4096]))+'};')
O.append('const U8 COM1E31[56]={'+hx(c(0x1E31,56))+'};\nconst U8 COM2072[49]={'+hx(c(0x2072,49))+'};\nconst U8 COM2056[28]={'+hx(c(0x2056,28))+'};')
info=[]
for n in range(8):
    d=lis(f'ENEMYDAT.00{n}'); a=lis(f'ENEMYAPP.00{n}'); nf,na=struct.unpack('<H',d[:2])[0],struct.unpack('<H',a[:2])[0]
    for k,v in(('D',d),('A',a)): O.append(f'#ifndef SUB\nstatic const U8 {k}{n}[] __attribute__((aligned(2)))={{'+hx(v[2:])+'};\n#endif')   # SUB : programme du Mega-CD
    P=[]
    for v in 'ABC':
        try: q=lis(f'ENEMYPAT.0{n}{v}')
        except OSError: P.append('0'); continue
        k=struct.unpack('<H',q[:2])[0]; L=[q[2+13*i:15+13*i].split(b'\0')[0].decode('latin1').lower() for i in range(k)]; manque=[x for x in L if x not in num]
        if manque: print('niveau',n,v,'images absentes',manque)
        O.append(f'static const U16 P{n}{v}[]={{{k},'+hx(num.get(x,num['null'] if 'null' in num else 0) for x in L)+'};'); P.append(f'P{n}{v}')
    info.append((n,nf,na,P))
O.append('static const U16 P80[18]={'+hx(num[x.lower()] for x in T['motifs80'])+'};')
O.append('#ifdef SUB\nextern const U8 ZONE_D[],ZONE_A[];   /* recopiees par le processeur principal au debut du niveau */\n'+'\n'.join(f'#define D{n} ZONE_D\n#define A{n} ZONE_A' for n in range(8))+'\n#endif')
O.append('void jeu_donnees(U16 n){ U16 i; for(i=0;i<18;i++) pat[128+i]=&IM[P80[i]]; switch(n){')
for n,nf,na,P in info: O.append(f' case {n}: DAT=D{n}; APP=A{n}; nfiches={nf}; apfin={na-1}; PATN[0]={P[0]}; PATN[1]={P[1]}; PATN[2]={P[2]}; break;')
O.append(' } }'); open(os.path.join(R,'src','jeu_donnees.c'),'w').write('\n'.join(O)+'\n')
i=0; H=['/* genere par gen/jeu_donnees.py */']
for k,v in(('IM_BAL0',0),('IM_DEB0',13),('IM_ECL0',21),('IM_BOUT',num['baku.004']),('IM_GROS',num['baku.003']),('IM_MOY',num['baku.001']),('IM_VAIS',29),('IM_MORT',30),('IM_ETO0',31),('IM_CADRE',36),('IM_HUN0',num['hunsya.000']),('IM_HUN1',num['hunsya.001']),('IM_FIN',num['gameover']),('IM_PAIRE',num['paire.0']),('IM_RAYON',num['rayon.1']),('NIM',len(ordre))): H.append(f'#define {k} {v}')
open(os.path.join(R,'src','images.h'),'w').write('\n'.join(H)+'\n'); json.dump(ordre,open(os.path.join(R,'gen','ordre.json'),'w')); print(len(ordre),'images',info)

# distances des missiles : dist(dx,dy) de jeu.c pour des ecarts de 0 a 255, mots dans l'ordre dy, dx (lue par cible_proche)
def dist(a,b):
    if a<=b: a,b=b,a
    if not b: return a
    e=2*a; s=b*b; d=e*e+s; a+=e*s//d; b=b*s//d; e=2*a; s=b*b; return a+e*s//(e*e+s)
open(os.path.join(R,'src','dist.bin'),'wb').write(b''.join(struct.pack('>H',dist(x,y)) for y in range(256) for x in range(256)))
# la meme pour le Mega-CD, en octets : distance moins le plus grand des deux ecarts
open(os.path.join(R,'src','distb.bin'),'wb').write(bytes(dist(x,y)-max(x,y) for y in range(256) for x in range(256)))
