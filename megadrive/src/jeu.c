/* jeu.c : logique de Kotsujin (voir jeu.h). Chaque bloc porte l'adresse de la routine d'origine. */
#include "jeu.h"
#include "affiche.h"
#include "explos.h"
#include "corps.h"
#include "volets.h"
#include "donnees.h"
ENN enn[NENN]; U8 occ[NENN] __attribute__((aligned(4))); TIR tir[NTIR]; BAL bal[NBAL],*balact,*ballib; ECL ecl[NECL],*eclact,*ecllib; DEB deb[NDEB],*debact,*deblib;
PUC puc[NPUC],*pucact,*puclib; ETO eto[NETO],*etoact,*etolib; SEG segs[8][32]; S16 hpos[8],hx[8][160],hy[8][160]; S16 hang[8][160]; U16 pangle[8][32],plist[8][32];
LAS las[5]; LAS2 las2[5]; SEG lseg[5][8]; S16 lhx[5][64],lhy[5][64]; U8 lha[5][64]; JOU jou;
U32 alea; U16 niveau,image,position,defilpx,vitdef,partie,nid,fondu,rang; S16 fondupas,fondumin,fondumax;
U8 touche,ndem,f1707,f1708,f1709,f170a,f170b,aniv,cad30,simple,mania,message,pucsup,bonus45,bpl[4]; U16 etov,etost; S16 etocx,etocy; U8 etomode; U16 pucidx; U8 bilan=0xFF;
U16 defacc,defpas; U8 defchg; U16 defnouv,apnum,apfin,nfiches; const U8 *DAT,*APP; const IMG *pat[146]; const U16 *PATN[3]; void (*son)(U16),(*zik)(S16);
static S16 vitbal; static U8 cpt4ced; U8 touch0; static U16 sonprio;
S16 tx,ty,tw,th;                     /* 62A1 62B8 4C1C 4C1E : boite testee */
static S16 bx_,by_; static U16 t_n,t_ang,t_type; static S16 t_dx,t_dy,t_v;   /* 4C2A 4C22 4C28 4C20 4C24 4C26 */
/* tirs en vol pendant la passe des ennemis (ils ne bougent qu'apres) : bords de la boite deja calcules ; x0>x1 : hors jeu ; fin : t=0 */
typedef struct { S16 x0,x1,y0,y1; } CADRE; CADRE cadres[2];   /* lus par logique_a.s */
#define ctirs cadres[0]
#define clas cadres[1]
#define POURASM __attribute__((used,noinline))
    /* cadre de tous les tirs, de tous les segments de laser */
#define VIDE(c) { c.x0=c.y0=0x7FFF; c.x1=c.y1=-0x8000; }
#define ETEND(c,a) { if((a)->x0<c.x0) c.x0=(a)->x0; if((a)->x1>c.x1) c.x1=(a)->x1; if((a)->y0<c.y0) c.y0=(a)->y0; if((a)->y1>c.y1) c.y1=(a)->y1; }
#define FIN(a) { (a)->t=0; (a)->x0=(a)->y0=-0x8000; (a)->x1=(a)->y1=0x7FFF; }
static inline U8 loin(const CADRE *c,S16 x,S16 y,S16 w,S16 h){ return (S16)(x+w)<c->x0||(S16)(x-w)>c->x1||(S16)(y+h)<c->y0||(S16)(y-h)>c->y1; }
static inline U8 dehors(const CADRE *c){ return (S16)(tx+tw)<c->x0||(S16)(tx-tw)>c->x1||(S16)(ty+th)<c->y0||(S16)(ty-th)>c->y1; }
BTIR btirs[NTIR+1];
static const U16 VITEF[10]={0,2,4,8,16,32,64,128,256,1284};                 /* E62 */
static const U8 VITBAL[10]={0xE1,0x1C,0x20,0x20,0x26,0x26,0x26,0x20,0x20,0x20};   /* A903 ; niveau 6 : pas relue (ACDD), celle du 5 reste */
static const S16 RANGBAL[6]={-8,-4,0,4,8,24};                     /* 9D76 -> 9E55 */
static const U16 PUCPTS[9]={5,10,20,40,80,160,320,640,1000};      /* A69E */
static const U8 DUREE[16]={0x14,0x1A,0x20,0x28,0x28,0x28,0x13,0x10,0x11,0x11,0x11,0x11,0x10,0x13,0x13,0x18}, RVIE[7]={0x10,0x13,0x13,0x18,0x18,0x20,0x28};
static const U16 BONUS[4]={0x10C,0x116,0x11A,0x11E};
static const U8 DIRS[16]={0x20,0,0x10,0x20,0x18,0x1C,0x14,0x18,8,4,0xC,8,0x20,0,0x10,0x20};
static const U8 FORCE[0x2F]={1,1,1,1,1,1,1,1,1,2,2,2,2,2,2,2,2,2,1,1,1,1,2,2,2,2,2,2,2,3,1,2,0,2,4,4,4,4,4,3,3,1,3,2,2,2,2};   /* 1734 */

#define ARG(p,o) ((U16)((p)[o]|((p)[(o)+1]<<8)))
#define LE(p,o) ((S16)ARG(p,o))
#define JX jou.x
#define JY ((S16)(jou.y+0x160))
static inline S16 abs16(S16 v){ return v<0?-v:v; }

static inline S32 mul16(S16 a,S16 b){ S32 r=a; __asm__("muls.w %1,%0":"+d"(r):"dm"(b):"cc"); return r; }   /* gcc appelle sinon une routine 32 bits */
static inline U16 place(const ENN *e){ U32 d=(U16)((const U8*)e-(const U8*)enn); __asm__("divu.w #56,%0":"+d"(d)::"cc"); return d; }
#define PLACE(e) place(e)
/* parcours des ennemis presents ; les groupes de quatre places vides sont sautes d'un coup */
#define PRESENTS(i,e) const U32 *o_; for(o_=(const U32*)occ,e=enn;o_<(const U32*)(occ+NENN);o_++) if(*o_==0xFFFFFFFF) e+=4; else for(i=0;i<4;i++,e++) if(((const U8*)o_)[i]!=0xFF)
/* C51E, C554 */
static inline U32 mulu16(U16 a,U16 b){ U32 r=a; __asm__("mulu.w %1,%0":"+d"(r):"dmi"(b):"cc"); return r; }
static inline U16 divu16(U32 n,U16 d){ __asm__("divu.w %1,%0":"+d"(n):"dm"(d):"cc"); return n; }   /* le quotient doit tenir sur 16 bits */
static inline U32 divise(U32 n,U32 d){ if(!(d>>16)&&(U16)(n>>16)<(U16)d) return divu16(n,d); return n/d; }
U16 hasard(void){ U16 l=alea; U32 r=mulu16(l,0x5D58); __asm__("swap %0; clr.w %0":"+d"(r)::"cc"); r+=mulu16(l,0x8B65)+1; alea=r; __asm__("clr.w %0; swap %0":"+d"(r)::"cc"); return r; }
U16 hasardn(U16 n){ return n?hasard()%n:0; }
/* D99C */
void vecteur(U16 a,S16 v,S16 *dx,S16 *dy){ const S16 *t=TRIG+((a&127)<<1); *dy=(S16)((S16)(t[1]*v)+8)>>4; *dx=(S16)((S16)(t[0]*v)+8)>>4; }
/* 99F0 : angle (128 pas) du point 0 vers le point 1 */
static const U16 TAN[15]={0xD,0x26,0x3F,0x59,0x73,0x8E,0xA9,0xC6,0xE3,0x102,0x122,0x144,0x169,0x190,0x1BA};
U16 angle(S16 x0,S16 y0,S16 x1,S16 y1){
  S16 dx=x1-x0,dy=y1-y0; U16 ax,ay,c,r; S16 s; const U16 *t=TAN;
  if(!dx) return y1<y0?0:0x40;
  if(!dy) return dx<0?0x60:0x20;
  ax=abs16(dx); ay=abs16(dy);
  if(ax>=ay){ if(dx>0){ c=0x20; s=dy>0?1:-1; } else { c=0x60; s=dy>0?-1:1; } r=divu16((U32)ay<<9,ax); }
  else { if(dy>0){ c=0x40; s=dx>0?-1:1; } else { c=0; s=dx>0?1:-1; } r=divu16((U32)ax<<9,ay); }
  while(t<TAN+15&&r>=*t){ c+=s; t++; }
  return c&127;
}
static inline U16 vise(S16 x,S16 y){ return angle(x>>6,y>>6,JX>>6,JY>>6); }                     /* 99E7 */
/* 9B48 : position absolue d'une piece accrochee */
static void absolu(const ENN *s,S16 *x,S16 *y){ const ENN *p=s; while(p->f1&0x100){ p=p->parent; if(p->f1&4){ *x+=p->vx; *y+=p->vy; return; } *x+=p->x; *y+=p->y; } }
static void posabs(const ENN *s,S16 *x,S16 *y){ if(s->f1&4){ *x=s->vx; *y=s->vy; return; } *x=s->x; *y=s->y; if(s->f1&0x100) absolu(s,x,y); }   /* 9B34 */
static inline U16 viseE(const ENN *s){ S16 x=s->x,y=s->y; if(s->f1&0x100) absolu(s,&x,&y); return vise(x,y); }   /* 99DF */
POURASM void dirige(ENN *s,U8 a){ a&=127; s->ang=a; vecteur(a,s->vit,&s->vx,&s->vy); }             /* 4E6E */
static inline const IMG *im(U16 i){ i&=0xFFFE; i+=i; return *(const IMG**)((U8*)pat+i); }   /* pat[i>>1] */
#define JOUE(n) bruit(n)
/* B3BF : priorite des bruitages, sans effet sur le jeu */
static void bruit(U16 n){ if(son) son(n); }
static void musique(S16 n){ if(zik) zik(n); }

/* --- listes ------------------------------------------------------------------------------------------------ */
static void listes_balles(void){ U16 i; for(i=0;i<NBAL;i++) bal[i].suiv=&bal[i+1]; bal[NBAL-1].suiv=0; ballib=bal; balact=0; }
static void listes_ecl(void){ U16 i; for(i=0;i<NECL;i++) ecl[i].suiv=&ecl[i+1]; ecl[NECL-1].suiv=0; ecllib=ecl; eclact=0; }   /* B5BE */
static void listes_deb(void){ U16 i; for(i=0;i<NDEB;i++) deb[i].suiv=&deb[i+1]; deb[NDEB-1].suiv=0; deblib=deb; debact=0; }   /* B70A */
static void listes_puc(void){ U16 i; for(i=0;i<NPUC;i++) puc[i].suiv=&puc[i+1]; puc[NPUC-1].suiv=0; puclib=puc; pucact=0; pucsup=0; }   /* A6B5 */
extern U8 eto_du;
static void listes_eto(void){ U16 i; eto_du=0; for(i=0;i<NETO;i++) eto[i].suiv=&eto[i+1]; eto[NETO-1].suiv=0; etolib=eto; etoact=0; etomode=0; etost=0x100; etocx=etocy=0; }   /* 3579 : 344E=etost 3450=etocy 3452=etocx */

/* 9E1E */
static void balle(S16 x,S16 y,U16 a,S16 v,U16 type){ BAL *b=ballib; if(!b) return; ballib=b->suiv; b->suiv=balact; balact=b;
  a&=127; b->ang=a; b->vue=0; b->x=x; b->y=y; b->type=type; vecteur(a,v+vitbal,&b->vx,&b->vy); W6(b)=0x100; }
/* 9E69 : la bombe change les tirs en eclats */
static void balles_effacees(void){ BAL *b; for(b=balact;b;b=b->suiv){ b->type=24; b->vue=0; W6(b)=0x100; } }
/* B72C */
static DEB *debris(S16 x,S16 y,U16 vb,U16 vn){ DEB *d=deblib; U16 a,v; if(!d) return 0; deblib=d->suiv; d->suiv=debact; debact=d;
  d->x=x; d->y=y; d->vue=0; W6(d)=0x100; d->vieb=0x28; d->frole=0; a=hasard()>>9; v=hasardn(vn)+vb; vecteur(a,v,&d->vx,&d->vy); d->img=hasardn(7); return d; }
#define DEBRIS(x,y) debris(x,y,13,10)
/* A6DE */
static void puce(S16 x,S16 y){ PUC *p=puclib; if(!p) return; puclib=p->suiv; p->suiv=pucact; pucact=p;
  if(x<0x200) x=0x200; else if(x>0x35C0) x=0x35C0;
  p->x=x; p->y=y; p->vx=hasardn(0x30)-0x18; p->vy=hasardn(0x40); p->ang=p->vue=0; W6(p)=0x100; p->img=0x10E; if(pucsup){ p->img=0x120; pucsup=0x3C; } }

/* --- images animees (42C4) ----------------------------------------------------------------------------------- */
U8 vue_anim(const IMG *m,U8 *a){   /* a[0]=angle a[1]=vue a[2]=b7 a[3]=b6 */
  U8 v,n; switch(m->type){
  case 0: return a[1];
  case 2: n=a[3]+aniv; if(n<m->per){ a[3]=n; return a[1]; } a[3]=n-m->per; v=a[1]+1; if(v>m->nv) v=0; return a[1]=v;
  case 8: n=a[3]+aniv; if(n<m->per){ a[3]=n; return a[1]; } a[3]=n-m->per; v=a[1]+1; if(v>m->nv) v=m->nv; return a[1]=v;
  case 4: n=a[3]+aniv; if(n<m->per){ a[3]=n; return a[1]; } a[3]=n-m->per; v=a[1]+a[2]; if(v>m->nv){ a[2]=-a[2]; v+=a[2]; } return a[1]=v;
  case 6: return ((U8)(a[0]+3)>>3)&15;
  case 14: return ((U8)(a[0]+2)>>2)&15;
  case 16: return ((U8)(a[0]+4)>>3)&7;
  case 12: return ((U8)(a[0]+8)>>4)&7;
  case 10: return a[1]=(a[0]==0||a[0]==64)?0:a[0]<64?2:1;
  } return 0; }

/* --- etoiles ------------------------------------------------------------------------------------------------- */
extern const S16 MVT[2048];
static ETO *eto_prend(void){ ETO *e=etolib; if(!e) return 0; etolib=e->suiv; e->suiv=etoact; etoact=e; return e; }
/* 35AD */
static void etoile(void){ ETO *e; if(etomode<7&&etomode>=3) return; e=eto_prend(); if(!e) return;
  if(etocy){ U16 r=hasardn(e->suiv?(U16)((e->suiv-eto)<<1):0xFFFF); e->x=(U16)((r<<6)-0x100)<<6; } else e->x=hasardn(0xE0)<<6;
  e->y=-0xC0; e->vit=hasardn(0x20)+0x20; e->ray=0x30; e->img=hasardn(5); e->col=0x8000; }
/* 364D */
static void etoile2(void){ ETO *e=eto_prend(); if(!e) return; e->x=(U16)(-hasardn(0x1C0))<<6; e->y=hasardn(0xC8)<<6; e->vit=hasardn(0x20)+0x20; e->ray=0x30; e->img=hasardn(5); e->col=0x8000; }
/* B600 : distance approchee ; a>=b apres echange */
static inline U32 mul48(U16 a,U32 b){ U32 h=mulu16(a,b>>16); __asm__("swap %0; clr.w %0":"+d"(h)::"cc"); return h+mulu16(a,b); }   /* a x b, 32 bits gardes */
static U32 pas_dist(U32 *a,U32 b){ U32 e=*a<<1,s=mulu16(b,b),d=mulu16(e,e)+s; *a+=divise(mul48(e,s),d); return s; }
static U32 dist(U32 a,U32 b){ U32 e,s,d,q; if(a<=b){ q=a; a=b; b=q; } if(!b) return a;
  e=a<<1; s=mulu16(b,b); d=mulu16(e,e)+s; a+=divise(mul48(e,s),d); b=divise(mul48(b,s),d); pas_dist(&a,b); return a; }
/* 36B3 */
void etoiles_a(void);
/* tourbillon de l'area 4 (mode 4) : la place d'une etoile ne depend que de son angle et de sa distance ; elle n'est calculee qu'a l'affichage, pour celles qui sont montrees (eto_du = 2), et pour toutes
   avant de changer de mode. etoiles_tour (logique_a.s) : etoiles cachees (masque), avance de l'angle, y du centre, toutes meme hors de l'ecran */
void etoiles_tour(U32 masque,U32 pas,S32 cy,U32 tout);
#define ETO_CY (etocx?etocy-8:etocy)   /* etocy a deja avance */
#ifndef REFC
#define TOURB (etomode==4&&niveau==4)
#else
#define TOURB 0
#endif
U8 eto_du; static void eto_solde(void){ if(TOURB){ etoiles_tour(0,eto_du==2,ETO_CY,1); eto_du=0; } else if(eto_du){ eto_du=0; etoiles_a(); } }   /* avant de toucher a la liste entre les deux */
static void etoiles(void){ ETO *e,*pr=0,*n; if(eto_du) eto_solde();
  if(!(image&7)){ etoile(); if(etocy) etoile(); }
#ifndef REFC
  if(TOURB&&!(etocx&&etocy+8>=0x6400)){ eto_du=2; if(etocx) etocy+=8; return; }
  if(!etomode&&etost==0x100&&!etocy){ eto_du=1; return; }   /* deplacees pendant leur affichage (anime_etoiles) */   /* mode 0 seulement : les autres ont une suite, plus bas (oubliee jusqu'au 26 decembre : la transition des niveaux 1 et 4 ne partait pas) */
#endif
  if((etomode<3||etomode>6)&&etost==0x100&&!etocy){ S16 y; for(e=etoact;e;e=n){ n=e->suiv; y=e->y+e->vit; e->y=y; if(y>=0x3200){ if(pr) pr->suiv=n; else etoact=n; e->suiv=etolib; etolib=e; } else pr=e; } }   /* cas courant : 256/256 */
  else for(e=etoact;e;e=n){ n=e->suiv;
    switch(etomode){
    case 3: e->b8=hasardn(0xFA)+0x20; e->rot=hasard()&0x3FF; break;      /* 36F1 */
    case 4: { U16 b=e->rot; if(niveau!=4){ U16 r=e->b8-((image>>1)&1); if(r<=8) r=0x12C; e->b8=r; b++; } b=(b+1)&0x3FF; e->rot=b;
      e->x=(S16)(mul16(MVT[b*2],e->b8)>>4)+etocx; e->col=0x8000; e->y=(S16)(mul16(MVT[b*2+1],e->b8)>>4)+etocy; } break;   /* 370D */
    case 5: { S16 x=e->x>>6,y=e->y>>6; U32 d; e->rot=(angle(0xE0,0x190,x,y)<<3)&0x3FF; d=dist(abs16(y-0x190),abs16(x-0xE0)); if(d>0x258) goto sort; e->b8=d; } break;   /* 379E */
    case 6: if(etocy>=0x20||etocy<0){ U16 b=(e->rot+1)&0x3FF; e->rot=b; e->x=(S16)(mul16(MVT[b*2],e->b8)>>4)+0x3800; e->y=(S16)(mul16(MVT[b*2+1],e->b8)>>4)+0x6400; e->col=0x8000;
      if(b<=0x300) e->rot=(hasardn(0x80)+0x300)&0x3FF; } break;          /* 380B */
    default: e->y+=(S16)(((U32)e->vit*etost)>>8); if(e->y>=0x3200) goto sort;
      if(etocy){ e->x+=(S16)(((S32)(S16)((S16)e->vit*etocy)*(S16)etost)>>16); e->col=0x8000; } break;   /* 3896 */
    } pr=e; continue;
   sort: if(pr) pr->suiv=n; else etoact=n; e->suiv=etolib; etolib=e;
  }
  switch(etomode){                                                       /* 38D8 */
  case 2: if(++etost>=0x100) etomode=0; break;
  case 1: if(!--etost) etomode=3; break;
  case 3: etost=0; etomode=4; break;
  case 4: if(etocx&&niveau==4){ etocy+=8; if(etocy>=0x6400){ etomode=0; etocy=0; etost=0x100; } } break;
  case 5: etost=0; etocy=0; etocx=0x10; etomode=6; break;
  case 7: { U16 i; etost-=4; if(etost<=0xE0){ etomode=5; for(i=0;i<30;i++) etoile2(); } } break;
  case 6: if(++etost>=0x64){ if(!(image&1)){ if(etocx<=0xA){ etost=0xC0; etocy=0; etomode=2; break; } etocx--; } } else if(!(image&3)&&etocx<0x20) etocx++;
    if(etocy>=0x20) etocy-=0x20; etocy+=etocx; break;
  } }

/* --- joueur -------------------------------------------------------------------------------------------------- */
static void point1000(void){ if(++jou.cpt5c<0x28) return; jou.cpt5c=0; jou.t5d=0xE0; if(!(jou.bouclier&1)) jou.bouclier|=0x81; else { jou.bouclier|=0x40; jou.score+=10000; } }   /* 614D */
static ENN *libre(S16 g); static U8 bonus_sort(const ENN *s,ENN **r); static void bonus_init(ENN *d,S16 x,S16 y);
/* 3277 */
static void touche_joueur(void){ ENN *d; U16 i;
  if(f1707&1||jou.mort||f170a&1) return;
  if(jou.bouclier&1){ jou.bouclier&=0x7E; jou.invinc=0x78; for(i=20;i;i--){ DEB *e=debris(jou.x,jou.y,0x19,0x28); if(!e) break; e->frole=1; e->img=7; } balles_effacees(); return; }
  jou.mort=0x24; if(jou.bonus!=2) jou.bonus-=2; jou.bonus2=0; jou.puces54=jou.puces55=0; jou.b56|=1; if(jou.rate!=0xFF) jou.rate++;
  jou.vue=0; W6(&jou)=0x100; JOUE(0x11);
  if(jou.vies) return; if(f1707&0xC0){ musique(-1); return; }                                             /* 3369 : fin de demo */
  d=libre(-2); if(!d) return; bonus_init(d,jou.x,jou.y); d->img=0x11C;
  if(d->y<0x1900){ if(d->ang<0x20||d->ang>=0x60) dirige(d,0x40-d->ang); } else if(d->ang>=0x20&&d->ang<=0x60) dirige(d,0x40-d->ang); }
/* 667C, 6671 */
static void eclat_mort(void){ ENN *d=libre(-1); if(d){ U16 i,a; d->x=hasardn(0xC00)-0x600+jou.x; d->y=hasardn(0xC00)-0x600+jou.y; i=hasardn(6); d->img=0x100+i*2; d->tempo=DUREE[i*2];
    d->f1=0x2000; d->touche=0; d->vue=0; W6(d)=0x100; d->tirs=0; d->op=0xB2; a=hasard()>>9; vecteur(a,hasardn(0x28)+0x19,&d->vx,&d->vy); }
  DEBRIS(jou.x,jou.y); }
static void tir_pose(TIR *t,S16 x,S16 y){ t->x=x; t->y=y; t->vue=0; W6(t)=0x100; }
/* 245E / 2484 : cherche n places consecutives, par paquets de n, dans les total places depuis la place deb */
static TIR *tir_place(U16 deb,U16 total,U16 n){ TIR *t=tir+deb; S16 r=total; U16 i; do { for(i=0;i<n&&t[i].img==-1;i++); if(i==n) return t; t+=n; r-=n; } while(r>0); return 0; }
static const U8 PRINC[7][2]={{0x06,2},{0x09,3},{0x0F,5},{0x0F,5},{0x15,7},{0x15,7},{0x15,7}};      /* 1E07 : total, nombre */
static const S16 PVX[7]={0,-0x78,0x78,-0xF0,0xF0,-0x168,0x168}, PVY[7]={-0x280,-0x276,-0x276,-0x24E,-0x24E,-0x212,-0x212};
static const S8 PIMG[7][7]={{-1,-1,-1,-1,-1,0,2},{4,-1,-1,-1,-1,0,2},{4,6,8,-1,-1,0x12,0x14},{0x16,6,8,-1,-1,0x12,0x14},{0x16,6,8,0xA,0xC,0x12,0x14},{0x16,0x18,0x1A,0xA,0xC,0x12,0x14},{0x16,0x18,0x1A,0x1C,0x1E,0,0}};
static void laser(U16 i,S16 a);
extern const U8 COM1E31[56]; extern const U8 COM2072[49]; extern const U8 COM2056[28];
/* 2205 */
static void tire(void){ U16 a=(U8)jou.arme; TIR *t; U16 k,n; const S8 *p;
  if(jou.tarme==1){ switch(a){                                           /* table 1DE3 : lasers */
    case 0: case 1: laser(0,-8); laser(1,8); break;                      /* 24F8 */
    case 2: case 3: laser(2,0); laser(0,-8); laser(1,8); break;          /* 24F0 */
    case 4: case 5: laser(2,-16); laser(3,16); laser(0,-5); laser(1,5); break;   /* 24CE */
    default: laser(4,0); laser(2,-16); laser(3,16); laser(0,-8); laser(1,8); break; }   /* 24B2 */
    return; }
  if(jou.tarme==2){ const U8 *q=COM2072+0x23+a*2; t=tir_place(0,q[0],q[1]); if(!t) return; JOUE(0x16);   /* 2224, table 2095 */
    t->x=jou.x; t->y=jou.y-0x200; t->f=0x8000; t->img=a*2+0x2C; t->vue=0; t->vx=hasardn(0xA0)-0x50; t->vy=(S16)0xFD80; return; }
  t=tir_place(0,PRINC[a][0],PRINC[a][1]); if(!t) return; JOUE(0x18);      /* 2262 */
  n=PRINC[a][1]; p=(const S8*)COM1E31+a*7;
  for(k=0;k<n;k++){ t[k].x=jou.x; t[k].y=jou.y-0x200; t[k].f=0; t[k].vue=0; t[k].vx=PVX[k]; t[k].vy=PVY[k]; t[k].img=p[k]; }
  if(jou.arme) return;
  t[0].x=jou.x-0x180; t[1].x=jou.x+0x180; t[1].vx=0; t[1].vy=(S16)0xFD80; }
/* 2325.. : armes secondaires */
static void sec(TIR *t,S16 vx,S16 vy){ if(t->img!=-1) return; tir_pose(t,jou.x,jou.y); t->f=1; t->img=0x3A; t->vx=vx; t->vy=vy; }
static void sec_force(TIR *t){ tir_pose(t,jou.x,jou.y); t->f=1; t->img=0x3A; }
static void tire2(void){ TIR *t=tir+30; U16 n=jou.sub&3;                 /* 22DE */
  jou.ang++; if(jou.sub<0) return;
  if(jou.tsub==1){ const U8 *p=COM2056+8; TIR *q; U16 k=COM2056[n*2+1],tot=COM2056[n*2]; q=tir_place(30,tot,k); if(!q) return; p+=n*5;   /* 239E : tables 2056, 205E */
    for(;k;k--,q++,p++){ q->x=jou.x; q->y=jou.y; q->vue=0; W6(q)=0x100; q->f=3; q->img=0x3E; q->ang=*p; } return; }
  if(jou.tsub==2){ static const U8 PAS[4]={0x40,0x2A,0x20,0x19}; U16 i=2+n; U8 a; TIR *q; U16 k; if(image&1) return; a=jou.ang;        /* 23DB.. */
    for(k=0;k<i;k++){ q=tir_place(30+k*3,3,1); if(q){ q->x=jou.x; q->y=jou.y; q->ang=a; vecteur(a,0x60,&q->vx,&q->vy); q->img=0x42; q->f=4; q->b6=0xC; } a+=PAS[n]; } return; }
  switch(n){                                                              /* 1DF1 */
  case 3: sec(t+3,-0x20,-0x3B); if(t[4].img==-1){ t[4].vx=0x20; t[4].vy=-0x3B; sec_force(t+4); } goto deux;   /* 2370 ; 2386 oublie bx+2325 puis 233E */
  case 2: sec(t,0,-0x40);                                                 /* 236B */
  case 1: deux: sec(t+1,-0x14,-0x3F); sec(t+2,0x14,-0x3F); break;         /* 233E */
  default: sec(t,0,-0x40); } }                                            /* 2313 */

/* --- lasers a tete chercheuse ---------------------------------------------------------------------------------- */
#ifndef REFC
void las_segs_a(LAS *l,U32 i); static inline void las_segs(LAS *l){ las_segs_a(l,l-las); }   /* logique_a.s */
#else
static void las_segs(LAS *l){ U16 i=l-las,n=l->nseg,b=(U16)l->tete>>1; SEG *s=lseg[i]; for(;n;n--,s++){ s->x=lhx[i][b]; s->y=lhy[i][b]; s->ang=lha[i][b]; b+=l->pas>>1; if(b>=64) b-=64; } }   /* 26BA */
#endif
/* 2506 */
static void laser(U16 i,S16 a){ LAS *l=&las[i]; LAS2 *m=&las2[i]; U16 k,p; if(l->tete!=-1) return; JOUE(0x14); a&=127;
  l->b6=0; l->tete=0; l->ang=a; l->x=m->x=jou.x; l->y=m->y=jou.y; p=(U8)jou.arme; l->b7=COM2072[0x1C+p]; l->vit=COM2072[14+p]; l->pas=4; l->nseg=8; m->e=COM2072[0x15+p]; l->image=COM2072[p*2]|(COM2072[p*2+1]<<8); m->vue=0; W6(m)=0x100;
  for(k=0;k<8;k++){ lseg[i][k].ang=lseg[i][k].vue=0; W6(&lseg[i][k])=0x100; } for(k=0;k<64;k++){ lhx[i][k]=jou.x; lhy[i][k]=jou.y; lha[i][k]=a; } las_segs(l); }
/* 270C + 21CF / 27D2 : tourne vers l'ennemi le plus proche ; mode 1 = distance pesee (4*dx+dy) */
/* logique_a.s : la plus proche (la derniere en cas d'egalite) ; der : gagnante precedente, essayee d'abord pour ecarter vite les autres */
const S16 *cible_proche(S32 x,S32 y,const S16 *l,U32 n,U32 der);
/* dist(), ou un nombre plus grand que best si une borne inferieure de dist() (verifiee pour tous les ecarts) depasse deja best */
POURASM U32 dist_b(U32 a,U32 b,U32 best){ U16 c; if(a<b){ c=a; a=b; b=c; } c=a-((U16)a>>4)+((U16)b>>2)+((U16)b>>4); if(c>1&&(U32)(c-1)>best) return 0x7FFFFFFF; return dist(a,b); }
typedef U32 __attribute__((may_alias)) U32A;
static U8 cibles_faites; static struct { S16 x,y; } ciblees[NENN]; static U16 nciblees;   /* les ennemis ne bougent plus quand tirs et lasers cherchent : une seule liste par image */
static void cibles_liste(void){ ENN *e; U16 i; S16 *q=&ciblees[0].x; cibles_faites=1; PRESENTS(i,e){ U16 f=e->f1; if(f&0xE504){ if(f&0xE400) continue; posabs(e,q,q+1); q+=2; } else { *(U32A*)q=*(const U32A*)&e->x; q+=2; } } nciblees=(U16)((U8*)q-(U8*)ciblees)>>2; }
const S16 *cible_large(S32 x,S32 y,const S16 *l,U32 n);   /* logique_a.s : mode 1, la plus petite 4*dx+dy (la derniere en cas d'egalite) ; n > 0 */
static void chasse(S16 x,S16 y,U8 *ang,U8 pas,U8 mode){ U16 i; U32 best=0xFFFFFFFF; S16 bx=0,by=0; const S16 *q;
  if(!cibles_faites) cibles_liste();
#ifndef REFC
  if(!mode){ static U16 der; const S16 *c=cible_proche(x,y,&ciblees[0].x,nciblees,der); if(c){ der=(U16)(c-&ciblees[0].x)>>1; best=0; bx=c[0]; by=c[1]; } } else if(nciblees){ const S16 *c=cible_large(x,y,&ciblees[0].x,nciblees); best=0; bx=c[0]; by=c[1]; }
#else
  for(q=&ciblees[0].x,i=nciblees;i;i--){ S16 ex=*q++,ey=*q++; U16 ax,ay; U32 d; ax=abs16((S16)(x-ex)>>6); ay=abs16((S16)(y-ey)>>6);
    if(!mode){ U16 a=ax,b=ay; if(a>best||b>best) continue; if(a<b){ a=ay; b=ax; }   /* dist() vaut au moins le plus grand des deux ecarts, et B-1 (verifie pour tous les ecarts) */
      a=a-(a>>4)+(b>>2)+(b>>4); if(a>1&&(U32)(a-1)>best) continue; }
    d=mode?((U32)ax<<2)+ay:dist(ax,ay); if(d<=best){ best=d; bx=ex; by=ey; } }
#endif
  if(best==0xFFFFFFFF) return; { U8 c=angle(x>>6,y>>6,bx>>6,by>>6),b=*ang,d=c-b; if(d){ d&=127; if(d<=0x40){ if(d<=pas) b=c; else b+=pas; } else { d=-d&127; if(d<=pas) b=c; else b-=pas; } } *ang=b&127; } }
/* 25E3 */
static void lasers(void){ LAS *l; LAS2 *m; U16 i; for(m=las2;m<las2+5;m++) if(m->e>=0) m->e--;
  for(i=0,l=las;i<5;i++,l++){ S16 dx,dy,x,y,b; if(l->tete==-1) continue;
    if(l->b6<0x40){ l->b6++; if(l->b6>=0xA) chasse(l->x,l->y,&l->ang,l->b7,1); }                          /* 2614 */
    vecteur(l->ang,l->vit,&dx,&dy); x=dx+l->x; if(x>0x6800||x<(S16)0xE800){ l->tete=-1; continue; } if(x>0x5400||x<(S16)0xFC00) l->b6=0x40; l->x=x;
    y=dy+l->y; if(y>0x51C0||y<(S16)0xD000){ l->tete=-1; continue; } if(y>0x35C0||y<(S16)0xFC00) l->b6=0x40; l->y=y;
    b=l->tete-2; if(b<0) b+=0x80; l->tete=b; b>>=1; lhy[i][b]=y; lhx[i][b]=x; lha[i][b]=l->ang; las_segs(l); } }

/* 20A6 */
POURASM void tir3(TIR *t){ S16 dx,dy;
    if(t->b6<=0x64){ t->b6++; if(t->b6>=0x10&&!(t->b6&1)) chasse(t->x,t->y,&t->ang,4,0); }            /* 20ED */
      if(!(++t->b7&1)){ TIR *q=tir_place(35,0x1E,1); if(q){ q->x=t->x; q->y=t->y; q->vue=0; W6(q)=0x100; q->img=0x40; q->f=0x6000; q->ang=0xC; } }
      vecteur(t->ang&127,0x30,&dx,&dy); t->x+=dx; if(t->x<-0x800||t->x>0x4000) goto fini; t->y+=dy; if(t->y<-0x800||t->y>0x3A00) goto fini; return;
 fini: t->img=-1; }
void tirs_a(void);
#ifndef REFC
static void tirs(void){ tirs_a(); lasers(); }
#else
static void tirs(void){ TIR *t=tir,*fin=tir+NTIR; for(;t<fin;t++){ S16 dx,dy; if(t->img==-1){ if(!((t-tir)&3)) while(t<fin&&(t[0].img&t[1].img&t[2].img&t[3].img)==-1) t+=4; if(t>=fin) break; if(t->img==-1) continue; }
    if(t->f&0x4000){ if(!--t->ang) t->img=-1; continue; }
    switch(t->f&0x7FFF){ 
    case 2: continue;
    case 3: tir3(t); continue;
    case 4: if(!--t->b6) goto fini; break;                                /* 21B5 */
    case 5: if(!--t->ang) goto fini; break;                               /* 20E3 */
    case 1: if(t->vy>-0x100) t->vy-=8; break; }                           /* 2178 */
    t->x+=t->vx; if(t->x<-0x800||t->x>0x5800) goto fini; t->y+=t->vy; if(t->y<-0x800||t->y>0x3A00) goto fini; continue;
   fini: t->img=-1; }
  lasers(); }
#endif

/* --- bombes (2AEF) --------------------------------------------------------------------------------------------- */
static void b_ferme(TIR *t,U16 n){ while(n--) (t++)->img=-1; jou.bombe=0; }
static void b_coins(TIR *t,S16 k){ S16 b=k<<6,d; d=b*3; t[0].x=jou.x-d; t[0].y=(b>>1)+jou.y; d>>=1; t[1].x=jou.x-d; t[1].y=(U16)b/3+jou.y; t[2].x=jou.x+d; t[2].y=t[1].y; t[3].x=jou.x+(S16)(b*3); t[3].y=t[0].y; }   /* 2C6B */
static void b_colonnes(TIR *t,U16 k){ U16 im1=0x44,im2=0x46,v,w,i,j; TIR *q=tir+65;       /* 2B3A ; t = coins (place 95) */
  if(k>=8){ k=q->vue&3; im1=0x4A; im2=0x4C; } w=W6(q); v=k;
  for(j=0;j<5;j++,q++){ S16 x=j?t[j-1].x:jou.x,y=(j?t[j-1].y:jou.y)-0x400; U16 c=im1;
    for(i=0;i<5;i++,q++){ q->x=x; q->y=y; q->ang=0; q->vue=v; W6(q)=w; q->img=c; q->f=0x8002; if(c==im1){ c=im2; y+=0x400; } y-=0xC00; } } }
static void bombe(void){ TIR *t; U16 i,n;
  if(jou.tbombe==0){ t=tir+95; n=jou.bombe;                               /* 2AFC */
    if(n==1){ jou.invinc=0xDC; jou.bombe++; for(i=0;i<4;i++){ t[i].x=jou.x; t[i].y=jou.y; t[i].img=0x48; t[i].f=0x8002; } for(i=0,t=tir+65;i<34;i++) tir_pose(t+i,t[i].x,t[i].y); return; }
    n=++jou.bombe; if(n<0x25){ b_coins(t,n-1); return; }
    JOUE(0x15); if(n>0xB2){ b_ferme(tir+65,39); return; }
    if(n>0xA0){ b_coins(t,(0xA0-(S16)n)*2+0x23); b_colonnes(t,(0xB2-n)>>1); return; }
    b_coins(t,0x23); b_colonnes(t,(n-0x23)>>1); return; }
  t=tir+65;
  if(jou.tbombe==1){                                                      /* 2804 */
    if(jou.bombe==1){ jou.invinc=0xB4; for(i=0;i<5;i++){ tir_pose(t+i,0x400+i*0xC00,0); t[i].y=hasardn(0x2000)+0x3700; t[i].vy=hasardn(0x60)+0xA0; t[i].vx=0x14; t[i].img=0x48; t[i].f=0x8002; } }
    else if(jou.bombe>0xA0){ b_ferme(t,35); return; }
    for(i=0;i<5;i++,t++){ t->y-=t->vy; if(!t->vx){ TIR *q; if(hasardn(10)) continue; q=tir_place(35,0x1E,1); if(!q) continue; { U16 h=0x2A00-t->y; if(t->y>0x2A00) continue; q->y=hasardn(h)+t->y+0x400; }
        q->x=hasardn(0x1800)-0xC00+t->x; q->vue=0; W6(q)=0x100; JOUE(0x11); q->img=0x4E; q->vx=0; q->vy=-0x60; q->f=0x8005; q->ang=0x10; t->vx=8; } t->vx--; }
    jou.bombe++; return; }
  n=jou.bombe; if(n>0xA0){ b_ferme(t,35); return; }                        /* 2926 */
  if(n==1){ JOUE(2); jou.invinc=0xB4; t[0].img=-1; for(i=1;i<35;i++){ t[i].vx=0; t[i].vue=0; W6(t+i)=0x100; t[i].img=0x52; t[i].f=0x8002; } }
  else if(n==0x41){ tir_pose(t,0x1C00,0x1900); t->img=0x54; t->f=0x8002; }
  else if(n>=0x4D){ if(n==0x4D){ static const S16 P[5][3]={{0x1C00,0x1500,0x50},{0xE00,0xC80,0x56},{0x2A00,0xC80,0x58},{0xE00,0x2580,0x5A},{0x2A00,0x2580,0x5C}}; for(i=0;i<5;i++){ tir_pose(t+i,P[i][0],P[i][1]); t[i].img=P[i][2]; t[i].f=0x8002; } for(;i<35;i++) t[i].img=-1; }
    jou.bombe++; return; }
  for(i=1;i<35;i++){ TIR *q=t+i; for(;;){ S16 r=q->vx-q->vy; if(r>0){ U16 v; q->vx=r; v=(U16)r/18; if((U8)v>7) v=7; q->vue=7-v; q->y=(S16)(TRIG[(q->ang&127)*2+1]*r)+0x1908; q->x=(S16)(TRIG[(q->ang&127)*2]*r)+0x1C08; break; }
      q->img=-1; if(hasardn(10)>2) break; q->img=0x52; q->vx=hasardn(0x28)+0x80; q->ang=hasard()&127; q->vy=hasardn(4)+6; } }
  jou.bombe++; }

/* 336F, AAE4, A985 : textes du panneau ; la duree du message SHIELD ON! se compte ici, comme dans l'original. Le dernier 0 des scores est fixe */
U8 pan_voulu[36] __attribute__((aligned(4))); U32 record=100000; static U32 pan_s,pan_r,pan_e;
static void chiffres(U8 *d,U32 v,U32 avant){ static const U32 DIX[8]={1,10,100,1000,10000,100000,1000000,10000000}; S16 i=7; U8 c;
  if(v-avant<100){ d[0]+=v-avant; while(*d>'9'){ if(d[1]==' ') d[1]='0'; while(*d>'9'){ *d-=10; d[1]++; } d++; } return; }   /* petit gain : simple report des retenues */
  while(i>0&&v<DIX[i]) d[i--]=' ';
  for(;i>0;i--){ U32 p=DIX[i]; c='0'; while(v>=p){ v-=p; c++; } d[i]=c; } d[0]='0'+(U8)v; }
U8 pan_credit='5',side=1;
void pan_debut(void){ pan_s=pan_r=0x80000000; pan_e=~0UL; /* au niveau 6 l'original n'ecrit pas le chiffre : il reste le 5 */ for(U16 i=0;i<36;i++) pan_voulu[i]=' '; pan_voulu[35]=pan_credit; if(finale) pan_voulu[34]='5'; }
void panneau(void){ U8 *d=pan_voulu; U16 i,b;
  if(jou.score!=pan_s){ chiffres(d+8,jou.score,pan_s); pan_s=jou.score; } if(jou.score>record) record=jou.score; if(record!=pan_r){ chiffres(d,record,pan_r); pan_r=record; }
  if(!niveau&&side==1) return;   /* 339A : au titre, seul l'habillage GRAPHIC 1 n'a que les scores */
  if(!(jou.bouclier&0xC0)){ U32 e=(U32)jou.bombes<<24|(U32)jou.vies<<16|(U16)(niveau<<8)|jou.cpt5c; if(e==pan_e) return; pan_e=e; } else pan_e=~0UL;
  for(i=0;i<5;i++) d[26+i]=i<jou.bombes?'^':' ';
  if(niveau!=7){ U8 v=jou.vies,t=' '; if(v>9){ t='0'; while(v>9){ v-=10; t++; } } d[31]='0'+v; d[32]=t; } else d[31]=d[32]=' ';
  if(niveau==7){ d[33]=' '; d[34]='X'; } else { d[33]='0'; if(niveau!=6) d[34]='0'+niveau; }
  if(jou.bouclier&0xC0){ if(!--jou.t5d) jou.bouclier&=0x3F; else if(!(image&8)){ const char *m=jou.bouclier&0x80?"SHIELD ON!":"100000 !!!"; for(i=0;i<10;i++) d[16+i]=m[i]|0x80; return; } }
  for(b=jou.cpt5c,i=0;i<10;i++) if(b>=4){ d[16+i]='%'; b-=4; } else { d[16+i]=b?'!'+b:' '; b=0; } }

/* 2F91 */
static void joueur(void){ U8 k;
  if(!(f1708&1)) return;
  panneau();
  k=touche;
  if(!(f1707&0x80)&&niveau!=6&&jou.score>=jou.extend){ if(jou.vies<0x63&&!jou.mort) jou.vies++; jou.extend+=100000; }
  if(jou.invinc) jou.invinc--;
  if(f170a&4){ if(jou.y>(S16)0xF000){ jou.y-=jou.cibley; if(jou.cibley<0x200) jou.cibley+=0x10; } return; }   /* 325E */
  if(f170a&2){ jou.roulis=0; if((U16)abs16(jou.x-0x1C00)>0x100||(U16)abs16(jou.y-0x2800)>0x100){ S16 dx,dy; vecteur(angle(jou.x>>6,jou.y>>6,0x70,0xA0),0x10,&dx,&dy); jou.x+=dx; jou.y+=dy; } return; }   /* 3218 */
  if(jou.mort){ if(jou.mort<=0x12){ if(jou.mort==0x12){ U16 i; for(i=0;i<8;i++) eclat_mort(); } eclat_mort(); }
    if(--jou.mort) goto fin;
    if(jou.vies!=0xFF){ if(!jou.vies){ f1708&=~1; return; } jou.vies--; }
    if(jou.bombes<3) jou.bombes=3; jou.cibley=0x2D00; jou.y=0x3980; jou.invinc=0xB4; jou.vue=0; jou.b6=0; jou.roulis=0;
    if(!rang||rang==10) goto fin; if(--jou.arme<0) jou.arme=0; if(jou.sub>=0) jou.sub--; goto fin; }
  if(jou.cibley!=-1){ if(jou.cibley<jou.y){ jou.y-=0x80; goto fin; } jou.cibley=-1; }
  if(jou.roulis>0){ jou.roulis-=4; if(jou.roulis<0) jou.roulis=0; } else { jou.roulis+=4; if(jou.roulis>=0) jou.roulis=0; }
  if(niveau==6) return;
  if(k&4){ jou.roulis-=8; if(jou.roulis<-0x30) jou.roulis=-0x30; } if(k&8){ jou.roulis+=8; if(jou.roulis>0x30) jou.roulis=0x30; }
  { U16 b=DIRS[k&15]>>1; S16 x=jou.x+jou.dep[b],y=jou.y+jou.dep[b+1]; if(x<0x300) x=0x300; if(x>0x3500) x=0x3500; if(y<0x400) y=0x400; if(y>0x2E00) y=0x2E00; jou.x=x; jou.y=y; }
  if(f170a&1) goto fin;
  if(!jou.bombe||jou.tbombe==1){
    if(k&0x10){ tire2(); if(!jou.delai){ tire(); jou.delai=jou.tarme==2?2:5; if(jou.tarme!=2) jou.delai--; } else jou.delai--; } else jou.delai=0;
    if(k&0x20&&!jou.bombe&&jou.bombes){ jou.b56|=0x80; jou.bombes--; jou.tbombe=jou.tarme==2?2:jou.tarme^1; jou.bombe=1; fondumax=0xFA0; fondumin=0x3E8; fondupas=-0x3C; fondu=0xFA0; balles_effacees(); } }
 fin: if(jou.bombe) bombe(); }

/* --- ennemis --------------------------------------------------------------------------------------------------- */
#ifdef REFC
static ENN *dans(U8 *o,S16 n){ for(;n>0;n--,o++) if(*o==0xFF){ *o=1; return &enn[o-occ]; } return 0; }
#else
ENN *dans_a(U8 *o,S16 n);   /* logique_a.s */
#define dans dans_a
#endif
/* 6395, 6382, 636D */
static ENN *libre(S16 g){ ENN *e; if(g==-1){ if((e=dans(occ+64,32))) return e; if((e=dans(occ+96,32))) return e; return dans(occ+32,32); }
  if(g==-2){ if((e=dans(occ+96,32))) return e; if((e=dans(occ+64,32))) return e; return dans(occ+32,32); } return dans(occ+(g<<5),32); }
/* 63C6 : depuis la place de l'ennemi courant jusqu'a la fin du groupe */
static ENN *libre_apres(U16 g,const ENN *s){ S16 i=PLACE(s); return dans(occ+i,(S16)((g<<5)+32-i)); }
/* places dont f2 a le bit 0x2000 (fiche seule ecrit f2) : cibles de la recherche 5C1D */
static struct { U16 e,o; } cibles[NENN]; static U8 ncib,est_cib[NENN];   /* adresses basses : la RAM est presque pleine */
#define HAUTE(t,a) ((t*)(BASE16|(a)))
static void cible(ENN *s){ U16 i=PLACE(s); if(!est_cib[i]){ est_cib[i]=1; cibles[ncib].e=(U16)(U32)s; cibles[ncib++].o=(U16)(U32)(occ+i); } }
#ifdef SUB
/* voyant READY (sub.c) : fiches que prend un boss quand il change de forme, par niveau (56 au 7 : vaincu, 170A n'y vient que 4 secondes apres) ; 
   DETRUITS (fiche x 28, fin 0) : mini-boss (250 points de vie ou plus, une seule apparition) et les deux bras du boss 7, quand ils sont detruits */
U8 phase; static const U8 PHASES[8][2]={{0,0},{54,133},{37,127},{125,166},{122,166},{184,188},{0,0},{37,56}};
#define PHASE_NEE(n) { if((n)&&((n)==PHASES[niveau][0]||(n)==PHASES[niveau][1])) phase=1; }
#define F_(n) ((n)*0x1C)
static const U16 DETRUITS[8][7]={{0},{F_(30)},{F_(67)},{F_(37)},{F_(40),F_(194)},{F_(63),F_(172),F_(133),F_(134),F_(168),F_(173)},{0},{F_(67),F_(39),F_(40)}};
#define PHASE_MORT(f) { const U16 *p_=DETRUITS[niveau]; U16 o_=(f)-DAT; for(;*p_;p_++) if(*p_==o_) phase=1; }
#else
#define PHASE_NEE(n)
#define PHASE_MORT(f)
#endif
/* 63D6 */
static void fiche(ENN *s,U16 n){ const U8 *f=DAT+n*0x1C; U16 v,i; PHASE_NEE(n)
  s->fiche=f; s->vit=LE(f,4); s->op=f[7]; s->touche=0; s->tempo=ARG(f,8); s->script=DAT+ARG(f,10); s->tirs=LE(f,0x14); s->id=0; s->defil=defilpx; s->f1=ARG(f,12); s->f2=ARG(f,14); if(s->f2&0x2000) cible(s);
  v=ARG(f,0); if(rang>=10) v+=v; if(s->f1&0x40&&jou.tarme==1) v=(U16)(v*RVIE[(U8)jou.arme])>>4;
  s->vie=v; s->viemax=v; s->vue=0; W6(s)=0x100;
  if(s->f1&0x400){ v=ARG(f,0x16)+0x86; if(v==0x8C) s->vue=hasardn(5)?0:1; s->img=v<<1; s->seg=0; s->tir=0; return; }     /* 652F */
  if(s->f1&0x26){ const U8 *l; U16 k; for(k=0;k<8&&hpos[k]!=-1;k++); if(k==8){ s->x=s->y=0x6400; return; }
    hpos[k]=0; s->seg=k; for(i=0;i<32;i++){ SEG *g=&segs[k][i]; g->x=g->y=0x6400; g->ang=g->vue=0; W6(g)=0x100; }
    for(i=0;i<160;i++){ hx[k][i]=s->x; hy[k][i]=s->y; } v=0; if(!(s->f1&4)) v=s->ang&127; for(i=0;i<160;i++) hang[k][i]=v;
    l=DAT+ARG(f,0x16); s->suite.l=ARG(l,0); for(i=1;i<32;i++) pangle[k][i]=s->suite.l; pangle[k][0]=ARG(l,2); s->img=ARG(f,0x16)+4; }
  else { s->img=ARG(f,0x16)<<1; s->seg=0; }
  s->tir=0; }
/* liste des morceaux : [0] = nombre, [1..] = images ; en donnees ou en memoire (E010) */
#define EN_RAM 0xE010
static inline U16 morceau(const ENN *s,U16 k){ return s->img>=EN_RAM?plist[s->seg][k]:ARG(DAT+s->img,k*2); }
static void meurt_place(ENN *s){ occ[PLACE(s)]=0xFF; }
/* 6550 : point de depart d'un tir */
static void depart(const ENN *s,S16 x,S16 y,U16 *fl){ U16 f=0; const ENN *p=s; for(;;){ f|=p->f1; if(p->f1&4){ x+=p->vx; y+=p->vy; break; } x+=p->x; y+=p->y; if(!(p->f1&0x100)) break; p=p->parent; } bx_=x; by_=y; *fl=f; }
/* 658D..662C */
static void eventail(const ENN *s,U16 fl){ U16 a,n; S16 pas=4;
  if(fl&1){ S16 ex=bx_-jou.x,ey; if(ex<0x1000&&ex>(S16)0xF000){ ey=by_-jou.y; if(ey<0xE00&&ey>(S16)0xF200) return; } }
  if(jou.invinc) return;
  a=t_ang; if(a==0xFFFE) a=(a&0xFF00)|s->ang; else if(a==0xFFFF) a=vise(bx_,by_); a&=127;
  n=t_n; if(n&0x8000){ n&=0x7FFF; pas=8; }
  if(!n) n=1; else if(n&1) a-=(n>>1)*pas; else { a-=(n-1)*pas; pas<<=1; }
  { U8 c=n; do { balle(bx_,by_,a,t_v,t_type<<1); a+=pas; } while(--c); } }
static void tirer(const ENN *s){ U16 fl; depart(s,t_dx,t_dy,&fl); eventail(s,fl); }                       /* 657D */
static void tir_seul(const ENN *s){ U16 fl; t_v=VITBAL[niveau]; depart(s,0,0,&fl); if(by_>0x1B80) return; eventail(s,1); }   /* 663F : entre en 658D, donc jamais de trop pres, meme pour un ennemi volant */
static void tir_vise(const ENN *s){ t_type=0; t_ang=0xFFFF; t_n=1; tir_seul(s); }                         /* 662D */
/* 678C, 6700, 674B, 67AD */
static void autour(const ENN *s,S16 *x,S16 *y){ const IMG *m=im(s->img); U16 a=(m->l8<<5)<<2,b=m->h<<5; *x=hasardn(a+a)-a; *y=hasardn(b+b)-b; }
static ENN *explo(const ENN *s){ ENN *d=libre(3); S16 x,y,px,py; if(!d) return 0; autour(s,&x,&y); posabs(s,&px,&py); d->x=x+px; d->y=y+py; d->f1=0x2000; d->img=hasard()&0x4000?0x104:0x102; d->touche=0; d->vue=0; W6(d)=0x100; d->tirs=0; d->op=0xB0; d->tempo=0x28; return d; }
static void explo2(const ENN *s){ ENN *d=explo(s); U16 a; if(!d) return; d->op=0xB2; a=hasard()>>9; vecteur(a,0x12,&d->vx,&d->vy); }
static void debris_autour(const ENN *s){ S16 x,y; autour(s,&x,&y); x+=s->x; y+=s->y; if(s->f1&0x100) absolu(s,&x,&y); DEBRIS(x,y); }
/* 676B */
static void impact(TIR *t){ if(t->img!=0x3A){ t->img=-1; return; } t->img=0x3C; W6(t)=0x100; t->f=0xC000; t->ang=0x1E; t->vue=0; }
/* B4DA, B48E */
static void eclair(S16 x,S16 y,U16 ty){ ECL *e=ecllib; if(!e) return; ecllib=e->suiv; e->suiv=eclact; eclact=e; e->x=x; e->y=y; W6(e)=0x100; e->type=ty; e->vue=ty>>8; }
static void eclair_tir(const TIR *t,U16 snd,U16 ty){ const IMG *m; U16 a,b; S16 x,y; if(f170a&0x80) return; JOUE(snd); m=IMT[t->img>>1]; a=(m->l8-1)<<8; x=hasardn(a+a)-a; b=(m->h-4)<<5; y=hasardn(b+b)-b; eclair(x+t->x,y+t->y,ty); }
static void eclair_las(const SEG *g){ S16 x,y; JOUE(13); x=g->x+hasardn(0x400)-0x200; y=g->y+hasardn(0x400)-0x200; eclair(x,y,1); }   /* B526 */
/* |a-b| > l comme l'original : signe pris avant le debordement (jl apres sub), donc un ecart de 32768 ou plus compte comme un contact */
static inline U8 hors2(S16 a,S16 b,S16 l){ S16 d=a-b; U16 u=d<0?-d:d; if(u<=(U16)l) return 0; if(u<0x7E00) return 1; { S32 e=(S32)a-b; if(e<0) e=-e; return e<32768; } }
static inline U8 hors(S16 d,S16 l){ return hors2(d,0,l); }
/* 6179 : lasers contre la boite tx,ty,tw,th ; vrai si l'ennemi est detruit ou touche */
BTIR blas[41]; 
#define las_refait jou.las_refait_
#define las_loin jou.las_loin_
                   /* segments des lasers en vol, meme recherche que les tirs */
static inline void boite_las(BTIR *a){ const SEG *g=(const SEG*)a->t; const IMG *m=IMT[18]; S16 x=g->x+m->dx,y=g->y+m->dy; if((U16)(x+0x3000)>0x8800||(U16)(y+0x3000)>0x7700) las_loin=1; a->x0=x-m->cw; a->x1=x+m->cw; a->y0=y-m->ch; a->y1=y+m->ch; }
#ifndef REFC
void boites_las_a(void);   /* logique_a.s */
#define boites_las boites_las_a
#else
POURASM void boites_las(void){ BTIR *a=blas; U16 i,n; CADRE c; las_refait=las_loin=0; VIDE(c);
  for(i=0;i<5;i++) if(las[i].tete!=-1){ SEG *g=lseg[i]; for(n=las[i].nseg;n;n--,g++){ a->t=(TIR*)g; boite_las(a); ETEND(c,a); a++; } } FIN(a); clas=c; }
#endif
#ifndef REFC
/* apres un contact, seuls les lasers touches ont bouge (bits de quels) : leurs boites sont refaites, celles des segments disparus ne touchent plus rien ; le cadre ne fait que grandir */
void las_refais(BTIR *q,const LAS *l);   /* logique_a.s : q = sa premiere boite (elles se suivent, dans l'ordre des segments) */
#define LAS_FIN(v) { while(quels){ quels--; las_refais(prem[quels],HAUTE(const LAS,la_[quels])); } return v; }
#define LAS_MARQUE(i) { U16 z_; BTIR *p_=a-((U16)(g-lseg[0])&7); for(z_=0;z_<quels&&prem[z_]!=p_;z_++); if(z_==quels){ prem[quels]=p_; la_[quels++]=(U16)(U32)l; } }
#else
#define LAS_FIN(v) return v
#define LAS_MARQUE(i) las_refait=1
#endif
static U8 lasers_touche(ENN *s){ BTIR *a; U8 vite; U16 quels=0; BTIR *prem[5]; U16 la_[5]; const IMG *m=IMT[18]; if(las_refait) boites_las(); if(!blas[0].t) return 0;
  vite=!las_loin&&(U16)(tx+0x2600)<0x7400&&(U16)(ty+0x2600)<0x7400&&(U16)tw<0x1000&&(U16)th<0x1000; if(vite&&dehors(&clas)) return 0;
  for(a=blas;;a++){ SEG *g; LAS *l; U16 i; if(vite) a=cherche_tir(a); g=(SEG*)a->t; if(!g) LAS_FIN(0); if(!vite&&(a->x0>a->x1||hors2(tx-g->x,m->dx,m->cw+tw)||hors2(ty-g->y,m->dy,m->ch+th))) continue;
      i=(U16)(g-lseg[0])>>3; l=&las[i]; LAS_MARQUE(i);
      { S16 b=l->tete+2; if(b>=0x80) b-=0x80; l->tete=b; b>>=1; l->x=lhx[i][b]; l->y=lhy[i][b]; l->ang=lha[i][b]; }
      if(--l->nseg) las_segs(l); else l->tete=-1;
      { BTIR *q; for(q=a+1;q->t&&(SEG*)q->t<lseg[i]+8;q++) if(q->x0<=q->x1) boite_las(q); /* pas un morceau deja perdu (las_refais) */ if(las_loin) vite=0; }   /* la suite du meme laser a bouge */
      if(s->f1&0x4000){ eclair_las(g); continue; }
      if(!(touch0&2)) s->touche|=1;
      if(--s->vie<=0){ jou.score+=ARG(s->fiche,2); LAS_FIN(1); }
      jou.score+=1; } }
static void boite_tir(BTIR *a){ const TIR *t=a->t; const IMG *m; if(t->img<0||t->f&0x2000){ a->x0=0x7FFF; a->x1=-0x8000; return; } m=IMT[t->img>>1]; { S16 x=t->x+m->dx,y=t->y+m->dy; a->x0=x-m->cw; a->x1=x+m->cw; a->y0=y-m->ch; a->y1=y+m->ch; } }
/* 6284 : tirs contre la boite */
static U8 tirs_touche(ENN *s,U16 f1){ BTIR *a; TIR *t; U8 vite; if(lasers_touche(s)) return 1;
  /* loin de l'ecran le calcul d'origine deborde : version lente ; sinon recherche en assembleur */
  vite=(U16)(tx+0x2600)<0x9600&&(U16)(ty+0x2600)<0x9600&&(U16)tw<0x1000&&(U16)th<0x1000; if(vite&&dehors(&ctirs)) return 0;
  for(a=btirs;;a++){ S16 i; if(vite) a=cherche_tir(a); if(!(t=a->t)) break; i=t->img; if(!vite){ const IMG *m; if(a->x0>a->x1) continue; m=IMT[i>>1]; if(hors2(tx-t->x,m->dx,m->cw+tw)) continue; if(hors2(ty-t->y,m->dy,m->ch+th)) continue; }
    if(t->f&0x8000){ if(touch0&8) continue; s->touche|=8; if(f1&0x4000){ eclair_tir(t,13,1); continue; } if((U16)i<0x3A) eclair_tir(t,12,((U16)(i-0x2C)/6)+2); else eclair_tir(t,12,0); }
    else { if(f1&0x4000){ eclair_tir(t,13,1); impact(t); boite_tir(a); ETEND(ctirs,a); continue; } eclair_tir(t,12,0); impact(t); boite_tir(a); ETEND(ctirs,a); }
    if(!(touch0&2)) s->touche|=1;
    s->vie-=FORCE[(U16)i>>1]; if(s->vie<=0){ jou.score+=ARG(s->fiche,2); return 1; }
    jou.score+=1; } return 0; }
/* 5FB1 */
POURASM void corps(void){ if(!(f1708&1)||jou.mort||jou.invinc) return; if(hors2(tx,jou.x,0x60+tw)) return; if(hors2(ty,jou.y+0x160,0x40+th)) return; touche_joueur(); }
static void boite(const ENN *s){ const IMG *m=im(s->img); S16 x,y; posabs(s,&x,&y); tx=x+m->dx; ty=y+m->dy; tw=m->cw; th=m->ch; }
/* 6A6A */
static void bonus_init(ENN *d,S16 x,S16 y){ U8 a=0; d->vue=0; W6(d)=0x100; d->touche=0; d->x=x; if(y<0x600) d->touche=0x80; else if(y>=0x2A00){ a=0x40; d->touche=0x80; } d->y=y;
  a=(hasardn(0x20)+0x30+a)&127; d->vit=15; dirige(d,a); d->f1=0x400; d->op=0xAD; d->tempo=0xFFFF; d->tirs=0; d->parent=0; d->vue=hasardn(3); d->b7=0xC; d->b6=hasard(); }
static U8 bonus_sort(const ENN *s,ENN **r){ ENN *d=libre(-2); *r=d; if(!d) return 0; bonus_init(d,s->x,s->y); return 1; }
/* 5EDD */
static void detache(ENN *p){ p->seg++; if(ARG(p->fiche,0)<=p->seg){ p->id=0; meurt_place(p); } }
/* 600F : le joueur prend un bonus ; 0 = pas touche ou change, 1 = a effacer */
POURASM U8 ramasse(ENN *s){ S16 d; U8 v; U16 im_; if(jou.mort) return 0; d=s->x-jou.x; if(hors(d,0x460)) return 0; d=s->y-(S16)(jou.y+0x160); if(hors(d,0x340)) return 0;
  if(s->img==0x10E){ im_=0x10E; goto change; }                                                           /* 612E : ax = image */
  if(s->img==0x118){ if(jou.vue!=0){ jou.puces55++; jou.score+=300; } else { jou.puces54++; jou.score+=50; } return 1; }
  JOUE(6); s->vue&=3; v=s->vue;
  if(s->img==0x116){ if(jou.sub<0){ jou.tsub=v; jou.sub=0; goto ok; } if(v!=jou.tsub){ jou.tsub=v; return 1; } if(jou.sub>=3) goto plein; jou.sub++; goto ok; }
  if(s->img==0x11A){ if(jou.bombes>=5) goto plein; jou.bombes++; return 1; }
  if(s->img==0x11C){ jou.tarme=v; if(v!=2) v^=1; jou.tsub=v; jou.sub=3; jou.arme=6; goto ok; }
  if(v!=jou.tarme){ jou.tarme=v; return 1; } if(jou.arme>=6) goto plein; jou.arme++;
 ok: im_=0x110; goto change;
 plein: point1000(); point1000(); jou.score+=500; im_=0x114;
 change: s->vue=0; s->img=im_; s->op=0x96; s->tempo=0x1E; s->vx=0; s->vy=-4; s->f1=0x2000; return 0; }

static void segs_histoire(ENN *s);
static void segs_chaine(ENN *s);
static void segs_lien(ENN *s);
static void detruit(ENN *s);
void hors_ecran(ENN *s);
void bilan_debut(void);
void efface(ENN *s);

/* 69BF */
POURASM void tir_auto(ENN *s){ if(!s->tirs||!rang) return; if(rang!=10){ if(image&1||s->tirs==-2) return; }
  s->tir++; { U16 p=ARG(s->fiche,0x12); if(p>s->tir) return; s->tir-=p; } t_type=ARG(s->fiche,0x10); t_ang=0xFFFF; t_n=1; t_v=VITBAL[niveau]; { U16 fl; depart(s,0,0,&fl); eventail(s,fl); }
  if(s->tirs<0||rang>=8) return; s->tirs--; }

/* fin commune 5B49 */
static U8 parent_mort(const ENN *p){ return p->op==0xB0||p->op==0xB1||p->op==0xBD||p->f1&0x200; }
void suite(ENN *s);
/* 598C : objets a plusieurs morceaux */
typedef struct { SEG *g; const U8 *img,*fl; U16 n,raw; S16 mx,my,w,h; U16 vif; S16 px,py; } MORC; U16 morceaux_a(MORC *o);   /* comme dans logique_a.s ; img : images (deux octets), fl : octets forts des drapeaux */
static void morceaux(ENN *s){ U16 n,k; const ENN *p; SEG *g;
  if(s->f1&0x20){ p=s->suite.e; if(s->id!=p->id){ efface(s); return; } if(p->f1&0x200||p->op==0xB0||p->op==0xB1||p->op==0xB2||p->op==0xB3||p->op==0xB6||p->op==0xBD||p->op==0xBE){ detruit(s); return; } segs_lien(s); }
  else if(s->f1&4) segs_chaine(s);
    if(s->f1&0x100){ p=s->parent; if(p->id!=s->id){ efface(s); return; } if(parent_mort(p)){ detruit(s); return; } }
  touch0=s->touche; s->touche&=0xC7; if(s->f1&0x2000) return;                                            /* 59CF */
  n=morceau(s,0); g=segs[s->seg];
#ifdef REFC
  for(k=1;k<=n;k++,g++){ U16 f=morceau(s,n+k); const IMG *m; if(f&0x2000) continue; m=im(morceau(s,k)); tx=g->x+m->dx; ty=g->y+m->dy; tw=m->cw; th=m->ch;
    if(!(f&0x8000)&&tirs_touche(s,f)){ detruit(s); return; } corps(); } }
#else
  /* meme chose ; morceaux_a (logique_a.s) saute les morceaux loin de tout (double laser du boss 3 : 80 par image) et s'arrete sur ceux a voir de pres ou qui changent d'image */
  { MORC mor,*o=&mor; const U8 *l; U8 ram=s->img>=EN_RAM,grand=1; l=ram?(const U8*)plist[s->seg]:DAT+s->img; o->n=n; o->g=g; o->img=l+2; o->fl=l+2+n*2+!ram; o->raw=0;
  for(;o->n;){ U16 f; const IMG *m;
    if(las_refait) boites_las();
    if(!grand&&!las_loin){ o->vif=f1708&1&&!jou.mort&&!jou.invinc; o->px=jou.x; o->py=jou.y+0x160; if(!morceaux_a(o)) return; }
    k=n-o->n+1; f=morceau(s,n+k); m=im(morceau(s,k)); o->raw=o->img[0]<<8|o->img[1]; o->mx=m->dx; o->my=m->dy; o->w=m->cw; o->h=m->ch; grand=(U16)m->cw>=0x1000||(U16)m->ch>=0x1000; g=o->g; o->g++; o->img+=2; o->fl+=2; o->n--;
    if(f&0x2000) continue; tx=g->x+m->dx; ty=g->y+m->dy; tw=m->cw; th=m->ch; if(!(f&0x8000)&&tirs_touche(s,f)){ detruit(s); return; } corps(); } } }
#endif
/* 5A67 */
static void apres_mort(ENN *s){ if(s->f1&2){ segs_histoire(s); return; } if(s->f1&4){ segs_chaine(s); return; } if(s->id!=s->suite.e->id){ efface(s); return; } segs_lien(s); }
/* 5A89 : un objet a morceaux est detruit */
static void detruit(ENN *s){ U16 v,i,n,k; s->touche=0; JOUE(0x11); s->f1|=0x2000; v=ARG(s->fiche,0x18); k=s->seg;
  if(v==0xFFFF){ s->op=0xBE; s->vie=0; s->tempo=60000; n=morceau(s,0); { U16 b[32]; for(i=0;i<=n&&i<32;i++) b[i]=morceau(s,i); for(i=0;i<=n&&i<32;i++) plist[k][i]=b[i]; } s->img=EN_RAM+(k<<6); }
  else { if(!v){ U16 c=((U16)s->fiche[6]<<1)+0x100; n=morceau(s,0); plist[k][0]=n; for(i=1;i<=n&&i<32;i++) plist[k][i]=c; v=EN_RAM+(k<<6); } s->img=v; s->op=0xBD; s->tempo=0x20; }
  if(s->f1&0x100){ const ENN *p=s->parent; if(parent_mort(p)){ S16 x,y; posabs(s,&x,&y); s->x=x; s->y=y; s->f1&=~0x100; } }
  apres_mort(s); }
/* 580F, 5840 */
POURASM void hors_ecran(ENN *s){ if(s->f2&0x400) bilan_debut(); if(s->f1&0x400&&s->img==0x10E&&s->x>=0&&s->x<=0x3800&&jou.bonus!=2) jou.bonus-=2; efface(s); }
void fin_boss(void);
POURASM void efface(ENN *s){ if(s->f2&0x800) f170a|=1; if(s->f1&0x26){ hpos[s->seg]=-1; s->seg=0; } if(s->f1&0x10) detache(s->parent);
  s->fiche=DAT+0xFFFF; occ[PLACE(s)]=0xFF; s->x=s->y=0x6400; s->id=0; if(s->f1&0x800) fin_boss(); }
void bilan_debut(void);
void fin_boss(void){ if(bilan!=0xFF) return; if(niveau==0){ fondumax=0xFA0; fondupas=15; bilan=0xFE; }                 /* 5892 */
  else if(niveau==6){ if(partie==1){ partie=2; bilan_debut(); return; } if(!mania) message=1; fondumin=0; fondupas=-5; bilan=0xFE; musique(-1); }   /* 5906 : LET'S PLAY MANIA, tant que ce rang n'est pas ouvert (main.c l'ecrit et le fait clignoter) */
  else if(niveau==5){ fondumax=0xFA0; fondupas=15; bilan=0xFE; musique(-1); }
  else { fondumin=0x3E8; fondumax=0x1068; fondupas=-20; fondu=0x1068; bilan_debut(); } }

/* 67BD : corps qui suit la trace de la tete */
static void segs_histoire(ENN *s){ S16 d=0; U16 k=s->seg,n=morceau(s,0),p=s->suite.l; S16 b; SEG *g=segs[k]; if(s->f1&1) d=(defilpx-s->defil)<<6;
  b=hpos[k]+(n-1)*p; if((U16)b>0x13E) b-=0x13E; 
  for(;n;n--,g++){ U16 i=(U16)b>>1; if(i<160){ g->x=hx[k][i]; g->y=hy[k][i]+d; g->ang=hang[k][i]; } b-=p; if(b<0) b+=0x13E; } }
/* 6835 : bras articule */
static void segs_chaine(ENN *s){ U16 k=s->seg,n; U16 *l=&pangle[k][1]; SEG *g=segs[k]; S16 x=s->x,y=s->y,dx,dy; U16 a; S16 *h;
  if(s->f1&0x100) absolu(s,&x,&y); a=(s->ang&127)<<3; if(s->f1&0x100&&s->parent->f1&6) a=(a+W6(s->parent))&0x3FF;
  vecteur((S16)a>>3,pangle[k][0],&dx,&dy); x+=dx+dx; y+=dy+dy; g->x=x; g->y=y; g->ang=(S16)a>>3; g++; n=morceau(s,0)&0xFF; h=&hang[k][1];
  { U16 v0=0xFFFF,l0=0;   /* bras ou laser droit : le meme vecteur d'un morceau a l'autre */
  do { a+=*h++; { U16 v=(U16)(a+4)>>3,q=*l++; v&=127; g->ang=v; if(v!=v0||q!=l0){ vecteur(v,q,&dx,&dy); v0=v; l0=q; } } x+=dx+dx; y+=dy+dy; g->x=x; g->y=y; g++; } while((U8)--n); }
  s->vx=x; s->vy=y; W6(s)=a; }
/* 6933 : lien tendu entre deux objets */
static void segs_lien(ENN *s){ S16 x,y,x2,y2,px,py; const ENN *p=s->suite.e; U16 n; U8 c; SEG *g=segs[s->seg]; posabs(s,&x,&y); x2=p->x; y2=p->y; if(p->f1&0x100) absolu(p,&x2,&y2); x2+=s->vx; y2+=s->vy;
  c=angle(x>>6,y>>6,x2>>6,y2>>6); n=morceau(s,0); px=(S16)(x2-x)/(S16)(n-1); py=(S16)(y2-y)/(S16)(n-1); for(;n;n--,g++){ g->x=x; g->y=y; g->ang=c; x+=px; y+=py; } }

/* 5E6F */
static void boum55(ENN *s,U8 t){ U16 b=((t&15)-1)&15; JOUE(DUREE[(b+6)&15]); s->tempo=DUREE[b]; s->img=0x100+b*2; s->vue=0; W6(s)=0x100; s->touche=0; s->f1|=0x2200; }
/* 5E1E : explosion d'un ennemi simple ; f = fiche lue avant */
static void puce_ennemie(ENN *s);
static void explose(ENN *s,const U8 *f){ U8 t; if(s->f1&0x800) f170a|=1; t=f[6];
  if(!t){ efface(s); return; }
  if(t==0xFF||t==0xFE){ if(t==0xFE) s->f1|=0x200; s->touche=0; s->op=0xB1; s->tempo=0xA0; s->f1|=0x2000; explo(s); explo(s); JOUE(0x10); return; }
  if(t==0xFD){ s->touche=0; s->op=0xB3; s->tempo=0xA0; s->f1|=0x2000; explo2(s); explo2(s); JOUE(0x10); return; }
  if(t&0x80){ s->op=0xB2; s->tirs=0; if(t&0x40) s->op=0xB6; } else { s->vx=s->vy=0; s->op=0xB0; if(t&0x40) s->op=0xB6; }
  boum55(s,t); }
/* 5C9D : un ennemi est detruit */
static void tue(ENN *s){ const U8 *f=s->fiche; U16 a=ARG(f,0x18),v=ARG(f,0x1A),i; ENN *d; S16 x,y; PHASE_MORT(f)
  switch(a){
  case 1: tir_mort: t_n=v>>8; t_ang=((U8)v==0||(U8)v==0xFF)?0xFFFF:(U8)v; t_type=ARG(f,0x10); tir_seul(s); break;
  case 2: posabs(s,&x,&y); s->x=x; s->y=y; i=s->id; fiche(s,v); s->id=i; return;                                  /* 5D68 */
  case 3: if(!bonus_sort(s,&d)) break; bonus3: if(v<3){ if(v==0&&++cpt4ced==5){ v=2; cpt4ced=0; } d->img=BONUS[v]; }                                 /* 5D0F */
      else if(++cpt4ced==5){ cpt4ced=0; d->img=BONUS[2]; } else { d->vue=v-3; d->b7=8; d->op=0xB8; d->img=BONUS[3]; } break;
  case 4: d=libre(-1); if(!d) break; fiche(d,v); d->vue=0; W6(d)=0x100; d->x=s->x; d->y=s->y; d->ang=s->ang; break;    /* 5DEA */
  case 5: if(!v){ posabs(s,&x,&y); { PUC *q=puclib; puce(x,y); if(q) q->vx=0; } } else for(i=v;i;i--){ posabs(s,&x,&y); puce(x,y); } break;       /* 5F2F */
  case 6: { U16 g=s->f1; i=s->id; fiche(s,v); s->id=i; s->f1|=g&0x100; return; }                                   /* 5D82 */
  case 7: puce_ennemie(s); break;                                               /* 5F57 */
  case 8: posabs(s,&x,&y); s->x=x; s->y=y; i=s->id; fiche(s,v); s->id=i; if(!f[6]){ efface(s); return; }            /* 5D9E */
      d=libre(-1); if(!d) return; d->x=s->x; d->y=s->y; d->defil=s->defil; d->f1=s->f1&9; d->img=s->img; 
      d->vx=d->vy=0; d->op=f[6]&0x40?0xB6:0xB0; boum55(d,f[6]); return;
  default: if(rang>=8) goto tir_mort; }
  if(s->f1&0x10){ ENN *p=s->parent; s->f1=0; if(s->id==p->id){ if(--p->vie==0){ U16 t=ARG(p->fiche,0x18);           /* 5EBF, 5F04 */
        if(t==3){ d=p; bonus_init(d,s->x,s->y); goto bonus3; }
        if(t==5){ occ[PLACE(p)]=0xFF; puce(s->x,s->y); }
        else occ[PLACE(p)]=0xFF;
        goto boum; }
      detache(p); } }
 boum: explose(s,f); }
/* 6A2A : l'original cherche a partir de la place de l'ennemi (di n'est pas initialise : la borne est au-dela du tableau) */
static void puce_ennemie(ENN *s){ ENN *d=dans(occ+PLACE(s),NENN-PLACE(s)); S16 x,y; if(!d) return; posabs(s,&x,&y); d->x=x; d->y=y; d->f1=0x408; d->op=0x80; d->tempo=0xFFFF; d->tirs=0; d->img=0x118; d->vue=hasardn(5)?0:1; }

/* 5C1D : contact avec un ennemi de la famille 0x2000 ; l'ordre de recherche est sans effet */
/* cible qui explose (images 128 et suivantes) : les tables de boites 8368, 8468, 8568, 8668 n'ont que 128 entrees, l'original lit la suivante, puis 8768 (adresses des images d'effets, puis des motifs) : le plus souvent negatif, donc pas de contact */
static const S16 HORS_TABLE[16]={(S16)0x9786,(S16)0x9C90,(S16)0xA7DA,(S16)0xE024,0x442E,0x50B8,5,5,5,5,6,6,0x5AC2,0x5AF4,(S16)0x87FE,(S16)0x98E8};
static U8 percute(const ENN *s){ U16 k=0; while(k<ncib){ const ENN *e=HAUTE(const ENN,cibles[k].e); S16 x,y,d; const IMG *m;
    if(!(e->f2&0x2000)){ est_cib[(U16)(cibles[k].o-(U16)(U32)occ)]=0; ncib--; cibles[k]=cibles[ncib]; continue; }
    if(*HAUTE(const U8,cibles[k++].o)==0xFF||(U16)(U32)e==(U16)(U32)s) continue; if(e->f1&0x104) posabs(e,&x,&y); else { x=e->x; y=e->y; }
    { S16 mx,my,mw,mh; if((U16)(e->img-0x100)<0x20){ U16 z=(e->img-0x100)>>1; mh=HORS_TABLE[z]; if(z>=14&&partie==2&&(niveau==7||(niveau==5&&z==14))) mh=0x5B26; m=pat[z]; mx=m->dy; my=m->cw; mw=m->ch; } else { m=im(e->img); mx=m->dx; my=m->dy; mw=m->cw; mh=m->ch; }
    d=tx-x-mx; if(d<0?-d>=tw+mw:d>tw+mw) continue; d=ty-y-my; if((S32)(d<0?-d:d)<(S16)(th+mh)) return 1; } } return 0; }
static U8 suite_liee(ENN *s){ const ENN *p;
  if(s->f1&0x26){ morceaux(s); return 1; }
  if(s->f1&0x100){ p=s->parent; if(p->op==0xB0||p->f1&0x200){ tue(s); return 1; } if(p->id!=s->id){ efface(s); return 1; } }
  if(s->f2&0x1000){ p=s->parent; if(parent_mort(p)){ tue(s); return 1; } }
  return 0; }
static inline __attribute__((always_inline)) void suite_boite(ENN *s){
  { S16 x,y,w,h; U16 f1=s->f1; U8 pres;                       /* boite en registres ; tx..th ne sont poses que si un contact est possible */
#define POSE { tx=x; ty=y; tw=w; th=h; }
    if(f1&0x104){ boite(s); x=tx; y=ty; w=tw; h=th; } else { const IMG *m=im(s->img); x=s->x+m->dx; y=s->y+m->dy; w=m->cw; h=m->ch; }
    pres=(U16)(x+0x2600)<0x7400&&(U16)(y+0x2600)<0x7400&&(U16)w<0x1000&&(U16)h<0x1000;   /* pas de debordement possible */
    if(!(f1&0x8000)){ touch0=s->touche; s->touche&=0xC7;
      if(f1708&1){ if(las_refait) boites_las();
        if(!(pres&&!las_loin&&loin(&ctirs,x,y,w,h)&&loin(&clas,x,y,w,h))){ POSE; if(tirs_touche(s,f1)){ tue(s); return; } } } }
    if(s->f2&0x4000){ POSE; if(percute(s)){ tue(s); return; } }
    if(!(s->f1&0x1001)&&f1708&1&&!jou.mort&&!jou.invinc){ if(pres){ S16 d=x-jou.x; if(d<0) d=-d; if(d>0x60+w) return; } POSE; corps(); } } }
POURASM void suite_bonus(ENN *s){ if(s->f1&0x400){ if(ramasse(s)) efface(s); return; } suite_boite(s); }
/* 5B49 ; recopie dans la boucle des ennemis, l'appel seul coutait 5 % d'une trame au niveau 7 */
static inline __attribute__((always_inline)) void suite_(ENN *s){
  if((s->f1&0x126||s->f2&0x1000)&&suite_liee(s)) return;
  if(s->tirs) tir_auto(s);
  if(!(s->f1&0x100)&&s->f1&9&&s->y>=0x41C0){ efface(s); return; }
  if(s->f1&0x2000) return;
  if(s->f1&0x400){ if(ramasse(s)) efface(s); return; }
  suite_boite(s); }
POURASM void suite(ENN *s){ suite_(s); }
/* cas le plus courant (objet intouchable, sans parent ni tir) : rien a faire */
#define SUITE(s) { if((s->f1&0x2126)!=0x2000||s->f2&0x1000||s->tirs||(s->f1&9&&s->y>=0x41C0)) suite(s); }
POURASM void bouge(ENN *s){ S16 v=s->vx+s->x; if(v>0x6800||v<(S16)0xE800){ hors_ecran(s); return; } s->x=v; v=s->vy+s->y; if(v>0x51C0||v<(S16)0xD000){ hors_ecran(s); return; } s->y=v;   /* 4E86 */
  if(s->f1&2){ U16 k=s->seg; S16 b=hpos[k]-2; if(b<0) b+=0x13E; hpos[k]=b; b>>=1; hy[k][b]=s->y; hx[k][b]=s->x; hang[k][b]=s->ang; segs_histoire(s); morceaux(s); return; }
  SUITE(s); }
static void texte_script(U16 bx,U8 attr,const U8 *c);
#define VA(a) { dirige(s,a); bouge(s); return; }
static U8 tourne4(U8 a,U8 c){ U8 d=c-a; if(!d) return a; d&=127; if(d<=0x40) return d<=4?c:a+4; d=-d&127; return d>4?a-4:c; }
/* 5659 */
static void enfant(U16 g,U16 f,U16 a,S16 x,S16 y,ENN **r){ ENN *d=libre((S16)g); if(r) *r=d; if(!d) return; d->x=x; d->y=y; fiche(d,f); d->ang=a&127; vecteur(a&127,d->vit,&d->vx,&d->vy); }
/* 5694 */
static void origine(const ENN *s,const U8 *q,S16 *x,S16 *y){ *x=LE(q,6); *y=LE(q,8); if(s->f1&4){ *x+=s->vx; *y+=s->vy; } else { *x+=s->x; *y+=s->y; if(s->f1&0x100) absolu(s,x,y); } }
static void trois(const ENN *s,const U8 *q,U16 a){ S16 x,y; U16 n=ARG(q,4); origine(s,q,&x,&y); if(n!=1){ if(n!=2){ enfant(ARG(q,2),ARG(q,0),a,x,y,0); a=(a&127)+0; } a++; enfant(ARG(q,2),ARG(q,0),a,x,y,0); a=(a&127)-2; } enfant(ARG(q,2),ARG(q,0),a,x,y,0); }   /* 55FF */
static void lie(ENN *s,ENN *d){ if(!s->id) s->id=nid++; d->id=s->id; }

/* 4E24 */
POURASM void ennemi(ENN *s,U8 vieux){ const U8 *q; U8 op,c; U16 a; ENN *d; S16 x,y; goto lu;   /* la premiere instruction est deja lue (ennemis) */
 encore: if(!--s->tempo){ vieux=s->op; s->op=*s->script++; s->tempo=1; } else vieux=s->op;
 lu: op=s->op; q=s->script; if(op<0x80) VA(op);
  switch(op){
  case 0x80: goto fin;
  case 0x81: saut: s->script+=LE(q,0); goto encore;
  case 0x82: s->op=vieux; s->script+=2; s->tempo+=ARG(q,0); goto encore;
  case 0x83: s->script+=12; t_type=ARG(q,0); t_v=LE(q,2); t_n=ARG(q,4); t_dx=LE(q,6); t_dy=LE(q,8); t_ang=ARG(q,10); tirer(s); goto encore;
  case 0x84: s->script++; c=*q; if(c==0xFF) c=viseE(s); dirige(s,c); goto fin;
  case 0x85: c=viseE(s)-s->ang; if(c) VA(c<=0x40?s->ang+1:s->ang-1); VA(s->ang);
  case 0x86: bouge(s); return;
  case 0x87: s->script++; dirige(s,*q+s->ang); goto encore;
  case 0x88: VA(tourne4(s->ang,viseE(s)));
  case 0x89: { U8 g; x=s->x; y=s->y; if(s->f1&0x100) absolu(s,&x,&y); g=(s->ang<=0x20||s->ang>=0x60)?(y<=JY):(y>=JY); if(!g) VA(s->ang); s->op=0x86; s->tempo=0xFFFF; dirige(s,x<JX?0x20:0x60); goto fin; }
  case 0x8A: case 0x8B: x=s->x; y=s->y; if(s->f1&0x100) absolu(s,&x,&y); if(!(op==0x8A?x>JX:y>JY)) q++; c=*q; s->op=c; dirige(s,c); s->tempo=1; s->script+=2; goto fin;
  case 0x8C: VA(viseE(s));
  case 0x8D: c=viseE(s)-s->ang; if(c){ c&=127; s->ang=(c<=0x40?s->ang+1:s->ang-1)&127; } goto encore;
  case 0x8E: goto encore;
  case 0x8F: if(s->id==s->parent->id&&!--s->parent->vie) s->parent->vie=-1; goto fin;
  case 0x90: s->script+=2; s->vue=q[0]>17?17:q[0];   /* tables de vues : 18 entrees */ goto encore;
  case 0x91: s->script+=2; s->vit+=LE(q,0); dirige(s,s->ang); goto encore;
  case 0x92: s->x+=LE(q,2); s->y+=LE(q,4); s->script+=6; s->img=ARG(q,0); s->vue=0; W6(s)=0x100; goto fin;
  case 0x93: s->script+=4; s->vx+=LE(q,0); s->vy+=LE(q,2); bouge(s); return;
  case 0x94: s->script+=12; a=ARG(q,10); c=a>>8; a&=0xFF; if(a==0xFF) a=viseE(s); a=(a+hasardn(c))&127; trois(s,q,a); goto encore;
  case 0x95: if(s->vy<0x80) s->vy+=5; bouge(s); return;
  case 0x96: if(s->tempo<=1){ efface(s); return; } bouge(s); return;
  case 0x97: if(hasard()>ARG(q,0)) s->script+=4; else s->script+=LE(q,2); goto encore;
  case 0x98: s->script+=2; s->f1&=ARG(q,0); goto fin;
  case 0x99: s->script+=2; s->f1|=ARG(q,0); goto fin;
  case 0x9A: case 0x9B: x=s->x; y=s->y; if(s->f1&0x100) absolu(s,&x,&y); if(op==0x9A?x>JX:y>JY) s->script+=2; else s->script+=LE(q,0); goto fin;
  case 0x9C: s->script++; s->b1=*q; goto encore;
  case 0x9E: s->script++; s->b2=*q; goto encore;
  case 0x9D: if(--s->b1) goto saut; s->script+=2; goto encore;
  case 0x9F: if(--s->b2) goto saut; s->script+=2; goto encore;
  case 0xA0: d=libre(LE(q,2)); goto accroche;                                                               /* 56BB */
  case 0xA2: d=libre_apres(ARG(q,2),s);                                                                      /* 570B */
   accroche: s->script+=12; if(d){ fiche(d,ARG(q,0)); d->x=LE(q,6); d->y=LE(q,8); a=ARG(q,10)&127; d->ang=a; vecteur(a,d->vit,&d->vx,&d->vy); d->f1|=0x100; d->parent=s; lie(s,d); } goto encore;
  case 0xA1: s->script+=12; a=ARG(q,10); if(a==0xFFFF) a=vise(s->x,s->y); trois(s,q,a); goto encore;                /* 55D8 */
  case 0xA3: s->script+=12; origine(s,q,&x,&y); enfant(ARG(q,2),ARG(q,0),ARG(q,10),x,y,&d); if(d){ d->f1|=0x10; d->parent=s; d->seg=0; lie(s,d); } goto encore;   /* 5592 */
  case 0xA4: { S16 bx=LE(q,0),by=LE(q,2),r=s->vit<<2; U16 u; s->tempo=0x7530; posabs(s,&x,&y); u=abs16(x-bx); if(u<=(U16)r){ u=abs16(y-by); if(u<(U16)r){ s->x=bx; s->y=by; s->script+=4; s->tempo=1; goto encore; } }
     c=angle(x,y,bx,by); s->ang=c; VA(c); }                                                                 /* 5074 */
  case 0xA5: s->script+=4; posabs(s,&x,&y); dirige(s,angle(x,y,LE(q,0),LE(q,2))); goto encore;
  case 0xA6: case 0xA7: s->script+=2; etocy+=LE(q,0); goto fin;
  case 0xA8: fiche(s,ARG(q,0)); goto fin;
  case 0xA9: efface(s); return;
  case 0xAA: tue(s); return;
  case 0xAB: s->script++; JOUE(*q); goto encore;
  case 0xAC: s->script+=5; texte_script(ARG(q,0),q[2],DAT+ARG(q,3)); goto encore;                              /* 5215 : textes de la fin */
  case 0xAD: if(s->img==0x11A||(U8)(s->b6+1)>=0x96){ if(s->img!=0x11A) s->b6++; s->b6=0; s->vue=(s->vue&3)+1; if(s->vue>=3) s->vue=0; } else { s->b6++; if(s->b6>=0x69&&!(image&7)) s->vue^=4; }   /* 5406 */
  case 0xB8: x=s->vx+s->x; if(x>=0x4800||x<=(S16)0xF000){ efface(s); return; } a=0;                          /* 543F */
     if(x>0x3600||x<0x200){ if(!(s->touche&0x40)){ c=-s->ang; goto rebond; } } else s->touche&=0xBF;
     s->x=x; y=s->vy+s->y; if(y>=0x4200||y<=(S16)0xF000){ efface(s); return; } if(y>0x2A00||y<0x600){ if(!(s->touche&0x80)){ c=0x40-s->ang; goto rebond; } } else s->touche&=0x7F;
     s->y=y; goto fin; rebond: if(!--s->b7){ s->op=0x86; s->tempo=0x2710; } dirige(s,c); goto fin;
  case 0xAE: s->script+=12; t_type=ARG(q,0); t_v=LE(q,2); t_dx=LE(q,6); t_dy=LE(q,8); t_n=ARG(q,4); a=ARG(q,10); c=a; { U16 l=a>>8; if(c==0xFF){ x=s->x+t_dx; y=s->y+t_dy; if(s->f1&0x100) absolu(s,&x,&y); c=vise(x,y); } else if(c==0xFE) c=s->ang; t_ang=(hasardn(l)+(c&127)-(l>>1))&127; } tirer(s); goto encore;   /* 54F6 */
  case 0xAF: s->script++; vitdef=*q; goto fin;
  case 0xB0: b0: if(s->tempo==1){ if(rang>=10) tir_vise(s); efface(s); return; } if(rang>=10&&!(s->tempo&7)) tir_vise(s); return;   /* 57E3 */
  case 0xB6: if(!(s->tempo&3)) debris_autour(s);
  case 0xB2: s->x+=s->vx; s->y+=s->vy; goto b0;
  case 0xB1: case 0xB3: if(!(s->tempo&7)){ JOUE(0x10); if(op==0xB1) explo(s); else explo2(s); } if(s->tempo>1) return;                /* 5738, 571F */
     JOUE(0x11); s->touche=0; s->f1|=0x2000; s->op=0xB0; s->tempo=0x28; s->img=0x106; s->vue=0; W6(s)=0x100; if(s->f1&0x800) fin_boss(); return;
  case 0xB4: x=s->x; y=s->y; if(s->f1&0x100) absolu(s,&x,&y); VA(tourne4(s->ang,angle(x>>6,y>>6,JX>>6,(JY>>6)-16)));   /* 52BC */
  case 0xB5: s->script++; c=*q; if(c==0xFF) c=viseE(s); s->ang=c&127; goto encore;
  case 0xB7: if(partie!=3) goto fin; tue(s); return;
  case 0xBD: if(s->tempo==1){ if(rang>=10) tir_vise(s); efface(s); return; } apres_mort(s); return;          /* 57C5 -> 5802 */
  case 0xBE: if(!(s->tempo&7)){ JOUE(0x10); a=s->vie; plist[s->seg][a+1]=0x100+((S8)s->fiche[6]<<1); s->vie=++a; if(a>=plist[s->seg][0]){ s->tempo=0x10; s->op=0xBD; } } apres_mort(s); return;   /* 5783 */
  case 0xC4: case 0xC5: s->script+=2; a=ARG(q,0)*10; if(op==0xC5) a+=fondu; fondu=a; goto fin;
  case 0xC6: musique(-1); goto fin;
  case 0xC7: s->script+=2; musique(ARG(q,0)); goto fin;                                                                    /* musique */
  case 0xC8: { U16 i=ARG(q,0)>>1,n=ARG(q,2),v=ARG(q,4); s->script+=6; for(;n;n--,i++){ if(i<32) pangle[s->seg][i]+=v; else plist[s->seg][i-32]+=v; } goto encore; }   /* 4EF4 */
  case 0xC9: posabs(s,&x,&y); if((s->f1&3)==3) y+=(U16)(defilpx-s->defil)<<6; VA(tourne4(s->ang,vise(x,y)));  /* 4F19 */
  case 0xCA: { S16 *h=&hang[s->seg][1]; a=ARG(q,0); s->script+=2; { U16 i; for(i=0;i<159;i++) h[i]+=a; } morceaux(s); return; }   /* 4F3C */
  case 0xCD: { S16 *h=(S16*)((U8*)hang[s->seg]+(ARG(q,0)-0xD410)); U16 n=ARG(q,2); a=ARG(q,4); s->script+=6; for(;n;n--) *h+++=a; morceaux(s); return; }
  case 0xCC: s->script+=16; d=libre(LE(q,2)); if(!d){ efface(s); return; } fiche(d,ARG(q,0)); x=LE(q,6); y=LE(q,8); if(s->f1&0x100) absolu(s,&x,&y); d->x=x; d->y=y; s->vx=LE(q,12); s->vy=LE(q,14);   /* 4F77 */
     a=ARG(q,10)&127; d->ang=a; vecteur(a,d->vit,&d->vx,&d->vy); d->f2|=0x1000; d->parent=s; lie(s,d); s->suite.e=d; goto encore;
  }
 fin: SUITE(s); }

/* 4D2A : apparitions */
static void motifs(void){ const U16 *l=PATN[partie]; U16 i,n=*l++; for(i=0;i<n;i++) pat[i]=&IM[l[i]]; partie++; }
static void apparitions(void){ while(apnum<=apfin){ const U8 *a=APP+apnum*12; S16 f; ENN *d; if(position<ARG(a,0)) return; apnum++; f=LE(a,10);
    if(f<0){ if(f==-1){ eto_solde(); if(niveau!=1){ if(etocx==0){ U16 i; etomode=7; for(i=0;i<64;i++) etoile(); etomode=3; etocx=0x3C00; etocy=(S16)0xCE00; } else { etomode=7; etost=0x100; etocy=0; etocx=0; } } else etomode=7; }
      else if(f==-2) f1709=1; else if(f==-10) motifs(); else { defnouv=ARG(a,2); defchg=1; } continue; }
    if((U16)f>nfiches) continue; d=libre(LE(a,2)); if(!d) continue; d->x=LE(a,4); d->ang=a[8]&127; fiche(d,f);
    { S16 y=LE(a,6); if(y==-1) y=-(S16)(im(d->img)->h<<6); d->y=y; } d->ang=a[8]&127; vecteur(d->ang,d->vit,&d->vx,&d->vy); } }

void presents_a(void);   /* logique_a.s : meme boucle */
void boites_tirs_a(void);
static void ennemis(void){ U16 i; ENN *s=enn; cibles_faites=0;   /* boites de tous les tirs */
#ifndef REFC
  boites_tirs_a();
#else
  { TIR *t; BTIR *a=btirs; CADRE c; VIDE(c); for(t=tir;t<tir+NTIR;t+=4){ if((t[0].img&t[1].img&t[2].img&t[3].img)<0) continue; for(i=0;i<4;i++) if(t[i].img>=0&&!(t[i].f&0x2000)){ a->t=t+i; boite_tir(a); ETEND(c,a); a++; } } FIN(a); ctirs=c; }   /* par quatre : les places libres valent -1 */
#endif
  las_refait=1;
  /* les instructions les plus frequentes sont traitees ici, le reste par ennemi() */
#ifndef REFC
  presents_a(); apparitions(); }
#else
  { PRESENTS(i,s){ U16 r; U8 op,vieux; if(s->f1&8){ s->y+=(U16)(defilpx-s->defil)<<6; s->defil=defilpx; }
     lit: r=s->tempo-1; vieux=op=s->op; if(!r){ op=*s->script++; s->op=op; r=1; } s->tempo=r;
      if(op!=0x80){
        if(op<0x80) dirige(s,op);
        else if(op!=0x86){ const U8 *q=s->script;
          if(op==0x82){ s->op=vieux; s->script+=2; s->tempo+=ARG(q,0); goto lit; }
          if(op==0x9D){ if(--s->b1) s->script+=LE(q,0); else s->script+=2; goto lit; }
          if(op==0x93){ s->script+=4; s->vx+=LE(q,0); s->vy+=LE(q,2); goto avance; }
          if(rang<10&&r!=1){ if(op==0xB2){ s->x+=s->vx; s->y+=s->vy; continue; } if(op==0xB0) continue; }
          ennemi(s,vieux); continue; }
       avance: if(s->f1&2){ bouge(s); continue; }
        { S16 v=s->vx+s->x; if(v>0x6800||v<(S16)0xE800){ hors_ecran(s); continue; } s->x=v; v=s->vy+s->y; if(v>0x51C0||v<(S16)0xD000){ hors_ecran(s); continue; } s->y=v; } }
      if((s->f1&0x2126)!=0x2000||s->f2&0x1000||s->tirs||(s->f1&9&&s->y>=0x41C0)) suite(s); } } apparitions(); }
#endif

POURASM U8 balle_touche(BAL *b){ if(f1708&1&&!jou.mort&&!jou.invinc){ const IMG *m=&IM[IM_BAL0+(b->type>>1)]; S16 d=b->x+m->dx-jou.x; if(!hors(d,0x60+m->cw)){ d=b->y+m->dy-(S16)(jou.y+0x160); if(d<0?-d<=0x40+m->ch:d<0x40+m->ch){ touche_joueur(); return 1; } } } return 0; }
#ifndef REFC
void balles_a(void);
#define balles balles_a
#else
/* 9E99 */
static void balles(void){ BAL *b,*pr=0,*n; for(b=balact;b;b=n){ S16 x=b->x+b->vx,y=b->y+b->vy; n=b->suiv; if(x>=0x39C0||x<=-0x200||y<=-0x200||y>=0x33C0) goto sort; b->x=x; b->y=y;
    if(b->type==24){ if(b->vue==3) goto sort; } else if(f1708&1&&!jou.mort&&!jou.invinc){ const IMG *m=&IM[IM_BAL0+(b->type>>1)]; S16 d=x+m->dx-jou.x; if(!hors(d,0x60+m->cw)){ d=y+m->dy-(S16)(jou.y+0x160); if(d<0?-d<=0x40+m->ch:d<0x40+m->ch){ touche_joueur(); goto sort; } } }
    pr=b; continue; sort: if(pr) pr->suiv=n; else balact=n; b->suiv=ballib; ballib=b; } }
#endif
/* B567 */
static void impacts(void){ ECL *e,*pr=0,*n; for(e=eclact;e;e=n){ n=e->suiv; if(e->type<5&&(S8)e->vue>=4){ if(pr) pr->suiv=n; else eclact=n; e->suiv=ecllib; ecllib=e; } else pr=e; } }
#ifndef REFC
void debris_a(void);
#define debris_bouge debris_a
#else
/* B7A5 */
static void debris_bouge(void){ DEB *d,*pr=0,*n; for(d=debact;d;d=n){ S16 v; n=d->suiv; if(!--d->vieb) goto sort; v=d->vx+d->x; if(v<=(S16)0xFC00||v>=0x3C00) goto sort; d->x=v; v=d->vy+d->y; if(v<=(S16)0xFC00||v>=0x3600) goto sort; d->y=v;
    if(!d->frole&&!jou.mort&&niveau!=6&&(U16)abs16(v-jou.y-0x160)<=0x100&&(U16)abs16(d->x-jou.x)<=0x180){ d->frole=1; jou.score++; jou.bonus2++; }
    pr=d; continue; sort: if(pr) pr->suiv=n; else debact=n; d->suiv=deblib; deblib=d; } }
#endif
/* A762 */
static void puces(void){ PUC *p,*pr=0,*n; if(pucsup&&!--pucsup) jou.bonus=2; for(p=pucact;p;p=n){ S16 x,y; n=p->suiv; if(p->img!=0x10E&&p->img!=0x120){ if(--p->b6) goto garde; goto sort; }
    if(p->vy<0x80) p->vy+=2; x=p->x+p->vx; if(x>=0x35C0||x<=0x200) p->vx=0; y=p->y+p->vy; if(y>=0x33C0) goto sort; p->x=x; p->y=y; 
    if(f1708&1&&!jou.mort&&!hors(x-jou.x,0x660)){ S16 d=y-jou.y-0x160; if(d<0?-d<=0x440:d<0x440){ JOUE(7); point1000(); if(p->img!=0x120){ jou.puces52++; jou.score+=PUCPTS[jou.bonus>>1]; { U8 b=jou.bonus>>1; if(jou.bonus>=0x10) pucsup=0x3C; else jou.bonus+=2; p->vue=b; p->img=0x112; } }
        else { jou.puces53++; jou.score+=3152; p->img=0x122; if(pucsup) pucsup=0x3C; } p->b6=0x1E; p->vx=0; p->vy=-4; } }
   garde: pr=p; continue; sort: if(pr) pr->suiv=n; else pucact=n; p->suiv=puclib; puclib=p; } }

/* --- bilan de fin de niveau (ADD8 a B179) : textes PC-98 de 16 points, un caractere = une case du plan A --------------- */
#ifdef ESSAI
U16 texte[21*32] __attribute__((aligned(4)));
#else
U16 *texte;
#endif
U8 txt_jeu;                                                                               /* jeu de caracteres charge : 0 niveaux, 1 fin, 2 questions, 3 saisie du nom */
#define TXT_TUILE TXT_TUILES[txt_jeu]
U8 bal_pret,texte_n,credits=4,finale; U32 b_total; static U16 b_t; static U8 b_attente; static U32 b_pas;
static SEG flamme;                                                                        /* 2CFC : flamme du vaisseau qui s'en va */
enum { BLANC,ROUGE,CYAN,JAUNE };
void ecrit(U16 bx,const char *c,U16 k){ U16 n=bx>>1,y=n/80,x=(n%80)>>1,*d=texte+((y-2)<<5)+x; for(;*c;c++) *d++=TXT_TUILE[k][*c-32]; }            /* C023 */
void nombre(U16 x,U16 y,U32 v,U16 k){ U16 *d=texte+((y-2)<<5)+(x>>1); S32 s=v; if(s<0) v=-v; do { *d--=TXT_TUILE[k]['0'-32+v%10]; v/=10; } while(v); if(s<0) *d=TXT_TUILE[k]['-'-32]; }   /* C066, C088 */
static void texte_script(U16 bx,U8 attr,const U8 *c){ U16 n=bx>>1,y=n/80,x=(n%80)>>1,*d,k=attr==0xC1?JAUNE:attr==0x41?ROUGE:attr==0xA1?CYAN:BLANC; if(y<2||y>22) return;
  if(!niveau) c+=6;   /* ouverture : l'image est centree (6 cases a droite), pas les textes, qui commencent par des blancs */
  texte_n=0xFF; for(d=texte+((y-2)<<5)+x;*c&&x<28;c++,x++){ if(*c==0x81){ c++; *d++=TXT_TUILE[JAUNE]['['-32]; } else *d++=*c>=32&&*c<96?TXT_TUILE[k][*c-32]:0; }
  { const U32 *z=(const U32*)texte; for(x=0;x<21*16;x++) if(*z++) return; texte_n=3; } }   /* efface par des blancs (nom du boss, apres 200 images) : rendre le plan A aux etoiles et aux boulettes */   /* 8163 : points de suspension */
static void total(void){ nombre(0x28,0x16,b_total,BLANC); }                              /* B12F */
void texte_efface(void){ U16 i; { U32 *z=(U32*)texte; for(i=0;i<21*16;i++) *z++=0; } texte_n=3; }
/* B17A */
void bilan_debut(void){ U16 i; ECL *e; musique(11); f170a|=0x80; listes_ecl(); texte_efface(); texte_n=0xFF;
  for(i=0,e=ecl;i<12;i++,e++){ e->x=0xF800; e->y=i<5?0x600:0x1800; e->type=5; e->vue=i; W6(e)=0x100; e->suiv=e+1; }
  e--; e->x=0x1C00; e->y=0xF100; e->vue=10+niveau; if(niveau==6){ e->type=6; e->vue=0; } if(niveau>6) e--;
  ecllib=e->suiv=0; eclact=ecl; b_attente=0x64; b_t=0; b_total=0; bilan=0; }
static void bilan_entre(void){ b_t=0; switch(++bilan){                                   /* ADEC */
  case 1: f170a|=2; b_attente=0x19; ecrit(0xDD4,"TOTAL           0",BLANC); total(); break;
  case 6: flamme.ang=0; flamme.vue=0; W6(&flamme)=0x100; f170a|=0xC; jou.cibley=(S16)0xFFC0; if(niveau==6) f170a|=0x10; { S32 t=b_total; if(t<0) t=-t; b_pas=t>=100000?10000:1000; } break;
  case 7: if(niveau!=6) b_attente=0x28; else if(!rang){ fondupas=-20; fondumin=0; bilan=0xFE; } else { bilan=0xFF; partie++; texte_efface(); listes_ecl(); } break;
  default: b_attente=0x19; } }
/* ADD8 : appele apres l'image ; vrai quand le niveau est fini (0987) */
bool_t bilan_suit(void){ U16 i,v; ECL *e; U32 p; if(bilan==0xFF) return 0; if(bilan==0xFE) return fondu==0||fondu==0xFA0; if(b_attente){ b_attente--; return 0; }
  switch(bilan){
  case 0: if(++b_t>=0x50){ bilan_entre(); break; } if(b_t>=0x3C) break;
    for(i=0,e=ecl;i<5;i++,e++) e->x=(U16)((i+3)*b_t<<5)-0xA00; for(i=0;i<6;i++,e++) e->x=0x3800-((6-i)*b_t<<5); if(e->y<0xF00) e->y+=0x80; break;
  case 1: ecrit(0x8CC,"CO2   CHIP   0*2000",BLANC); b_total+=jou.puces53*200UL; nombre(0x20,14,jou.puces53,BLANC); total(); bilan_entre(); break;
  case 2: ecrit(0x96C,"POINT CHIP   0*1000",BLANC); b_total+=jou.puces52*100UL; nombre(0x20,15,jou.puces52,BLANC); total(); bilan_entre(); break;
  case 3: ecrit(0xA18,"JUNK      0* 100",BLANC); b_total+=jou.bonus2*10UL; nombre(0x20,16,jou.bonus2,BLANC); bilan_entre(); break;
  case 4: ecrit(0xAB4,"BOMBER     0*5000",BLANC); b_total+=jou.bombes*500UL; nombre(0x20,17,jou.bombes,BLANC); total(); bilan_entre(); break;
  case 5: b_attente=0x19; v=b_t++;
    if(v==0){ if(jou.b56&2){ ecrit(0xB50,"CONTINUE       /10",CYAN); b_total/=10; ecrit(0xDD4,"TOTAL           0",BLANC); total(); } else if(!(jou.b56&1)){ ecrit(0xB50,"NO MISS         *2",ROUGE); b_total*=2; total(); } }
    else if(v==1){ if(!(jou.b56&0x81)){ ecrit(0xBEC,"NO BOMBER        *2",JAUNE); b_total*=2; total(); } }
    else if(v==2&&niveau==7){ ecrit(0xC98,"MISS   0*-100000",JAUNE); b_total-=jou.rate*10000UL; nombre(0x1A,20,jou.rate,JAUNE); total(); }
    else if(v==2&&niveau==6){ ecrit(0xC98,"LEFT    0*100000",JAUNE); b_total+=jou.vies*10000UL; nombre(0x1C,20,jou.vies,JAUNE); total(); }
    else if(v==3&&niveau==6){ ecrit(0xD34,"CREDIT   0*200000",JAUNE); b_total+=credits*20000UL; nombre(0x1C,21,credits,JAUNE); total(); }
    else bilan_entre(); break;
  case 6: p=b_pas; if(!b_total){ bilan_entre(); break; } if((S32)b_total<0){ if(p>-b_total) p=-b_total; b_total+=p; jou.score-=p; } else { if(p>b_total) p=b_total; b_total-=p; jou.score+=p; } break;
  case 7: fondupas=-20; fondumin=0; bilan=0xFE; break; }
  return 0; }
/* BB5F : le niveau 6 suit le 5 sans retour au noir ; le vaisseau sort par le haut, l'ecran blanchit, il revient au centre (BBDF) */
void jeu_finale(void){ jeu_niveau(6); fondumin=0x3E8; fondupas=0; f170a=9; f1708=1; finale=1; flamme.ang=flamme.vue=0; W6(&flamme)=0x100; }
static void finale_vaisseau(void){ if(fondu==0xFA0&&jou.y<0){ jou.y=0x2800; f170a&=~8; finale=2; } else jou.y-=0x10; }

/* rangees du decor (0EE0) : l'original garde les 50 dernieres rangees lues ; la rangee r (r-25 = premiere image ou elle peut se voir) prend la suivante de la carte,
   ou, des que 1709 est pose (avant les boss des niveaux 1 a 4 et 7), celle d'il y a 50 rangees : le decor tourne en boucle. lig : ces 50 rangees ; lig_r : premiere rangee pas encore choisie */
extern const U16 *rangees[26]; extern U16 rangee_vue; U16 lig[50],lig_r,lig_n,lig_suiv;
static void lignes_debut(void){ U16 i; for(i=0;i<50;i++) lig[i]=i<26?i:0; lig_n=lig_r=lig_suiv=26; rangee_vue=0xFFFF; }
static inline void lignes_suit(void){ U16 k=((defilpx>>3)+26-lig_r)&0x1FFF; for(;k;k--){ if(!f1709) lig[lig_n]=lig_suiv++; if(++lig_n==50) lig_n=0; lig_r++; } }
/* rangee de la carte pour la rangee r du decor ; pas encore choisie (chargee d'avance) : comme si 1709 ne changeait pas */
U16 decor_ligne(U16 r){ U16 k=(r-lig_r)&0x1FFF,i; if(k<0x1000){ if(!f1709) return lig_suiv+k; i=lig_n+k; } else i=lig_n+50-((lig_r-r)&0x1FFF); while(i>=50) i-=50; return lig[i]; }
void rangees_refait(U16 r){ U16 i; for(i=0;i<26;i++) rangees[i]=(const U16*)((const U8*)decor_carte+(U16)(decor_ligne(r+i)*56)); }   /* anime_etoiles, quand la rangee du bas change */
void jeu_image(void){ if(finale==1) finale_vaisseau(); balles(); etoiles(); impacts(); debris_bouge(); puces(); joueur(); ennemis(); if(!finale) tirs(); lignes_suit(); }   /* rangee : apres la logique, qui a pu poser 1709 */

/* 0EB3 : vues animees, clignotement, defilement, puis 1680. L'original peint du fond vers l'avant ; ici l'ordre est inverse
   (le premier sprite de la table est devant) et choisi pour que les debris et les etoiles manquent d'abord si la table est pleine. */
#define A_SPR  0x4000                                               /* palette 2 */
#define A_VIF  0x6000                                               /* palette 3 : coup recu */
static U8 accroche(const ENN *e,S16 *x,S16 *y){ const ENN *p=e; *x=e->x; *y=e->y; while(p->f1&0x100){ p=p->parent; if(p->id!=e->id) return 0; *x+=p->x; *y+=p->y; } return 1; }   /* 1393 */
#ifdef REFC
#define D(m,p,t) { const IMG *m_=(m); void *p_=(p); note(m_,p_); objet(m_,p_,(t)); }
#else
#define D(m,p,t) { objet((m),(p),(t)); }
#endif
const IMG *const IMB[13]={&IM[IM_BAL0+0],&IM[IM_BAL0+1],&IM[IM_BAL0+2],&IM[IM_BAL0+3],&IM[IM_BAL0+4],&IM[IM_BAL0+5],&IM[IM_BAL0+6],&IM[IM_BAL0+7],&IM[IM_BAL0+8],&IM[IM_BAL0+9],&IM[IM_BAL0+10],&IM[IM_BAL0+11],&IM[IM_BAL0+12]}; static const IMG *const IME[16]={&IM[IM_ECL0+0],&IM[IM_ECL0+1],&IM[IM_ECL0+2],&IM[IM_ECL0+3],&IM[IM_ECL0+4],&IM[IM_ECL0+5],&IM[IM_ECL0+6],&IM[IM_ECL0+7],&IM[IM_ECL0+8],&IM[IM_ECL0+9],&IM[IM_ECL0+10],&IM[IM_ECL0+11],&IM[IM_ECL0+12],&IM[IM_ECL0+13],&IM[IM_ECL0+14],&IM[IM_ECL0+15]}; void anime_eclairs(ECL *e,const IMG *const *t);
static const IMG *const IMD[8]={&IM[IM_DEB0+0],&IM[IM_DEB0+1],&IM[IM_DEB0+2],&IM[IM_DEB0+3],&IM[IM_DEB0+4],&IM[IM_DEB0+5],&IM[IM_DEB0+6],&IM[IM_DEB0+7]};
static U8 reste[2];   /* 0E5E : compteur d'animation laisse par le dernier objet dessine ; l'original anime les puces avec */
static U8 ligne;
/* elements de decor mis de cote par anim_fond : poses apres les tirs, donc derriere */
#define MAXFOND 32
typedef struct { U16 e,coul; S16 x,y; } FONDE; FONDE *fond_p; extern void anim_fond(void);
static void fond_pose(FONDE *f,FONDE *fin){ FONDE *g=f; U16 i,n=fin-f; if(!n) return;
#ifdef ESSAI
  U16 j=njrn;   /* deja au journal */
#endif
  if(ligne) g+=image%n;   /* une ligne deborde : les absents changent */
  for(i=n;i;i--){ ENN *e=(ENN*)(BASE16|g->e); S16 x=e->x,y=e->y; e->x=g->x; e->y=g->y; objet(im(e->img),e,g->coul); e->x=x; e->y=y; if(++g==fin) g=f; }
#ifdef ESSAI
  njrn=j;
#endif
}
#ifdef REFC
static bool_t fond_garde(const IMG *m,ENN *e,U16 vif){ if(m->anim!=anim_fond||!fond_p||!(e->f1&0x2000)||!fond_p->e||(S16)(e->y-m->ay)>=200*64) return 0; fond_p->e=(U16)(U32)e; fond_p->coul=vif; fond_p->x=e->x; fond_p->y=e->y; fond_p++; return 1; }
#define DF(m,p,t) { if(fond_garde(m,p,t)) note(m,p); else D(m,p,t); }
#else
#define DF D
#endif
extern void anim_ray(void);
#ifndef REFC
/* morceaux de meme image a la suite, a partir du dernier : g et l (fin de leur image dans la liste) juste apres lui. Laser du boss 3 : la moitie est hors de l'ecran, ecartee d'entree (meme calcul que
   vbord : xm, xl, ym, yl). Rend leur nombre (affiche_a.s) */
U16 anime_suite(const IMG *m,SEG *g,const U8 *l,U32 n,U32 vif,S32 xm,S32 xl,S32 ym,S32 yl);
#endif
void anime_compose(ENN *e,U32 vif){ S16 x,y;   /* objets a morceaux ou accroches ; appele par anime_ennemis */
#ifdef REFC
  if(e->f1&0x26){ U16 n=morceau(e,0),k; SEG *g=segs[e->seg]+n; for(k=n;k;k--){ g--; D(im(morceau(e,k)),g,vif); } }
#else
  if(e->f1&0x26){ U16 n=morceau(e,0); SEG *g=segs[e->seg]+n; const U8 *l=(e->img>=EN_RAM?(const U8*)plist[e->seg]:DAT+e->img)+n*2+2; U8 ram=e->img>=EN_RAM;
    while(n){ const IMG *m=im(ram?l[-2]<<8|l[-1]:l[-1]<<8|l[-2]); U16 r=anime_suite(m,g,l,n,vif,(S16)(m->ax-(m->bx<<6)),(S16)(m->lx<<6),(S16)(m->ay-(m->by<<6)),(S16)(m->ly<<6)); n-=r; g-=r; l-=r*2; } }
#endif
  else if(accroche(e,&x,&y)){ S16 x0=e->x,y0=e->y; e->x=x; e->y=y; DF(im(e->img),e,vif); e->x=x0; e->y=y0; } }
/* table des sprites pleine : l'image suivante commence par les ennemis (groupes de quatre places) puis par les debris qui ont manque, si bien que
   les absents changent a chaque image (clignotement) ; quand tout tient, l'ordre normal revient. Balles, vaisseau et tirs passent toujours avant. */
/* lasers bleus : un segment pose exactement sur le suivant est inutile ; deux segments voisins presque alignes font un seul sprite (images paire.*) */
#ifdef ESSAI
#define NOTE(m,p) note(m,p)
#else
#define NOTE(m,p)
#endif
#ifdef REFC
static void anime_lasers(void){ U16 i; for(i=0;i<5;i++) if(las[i].tete!=-1&&las[i].nseg){ const IMG *m=IMT[las[i].image>>2]; SEG *s=lseg[i],q[8],z[8]; U16 n=las[i].nseg,a=0,b=0;
    for(;n;){ if(n>1){ S16 dx=s[1].x-s->x,dy=s[1].y-s->y; U16 d=((s[1].ang-s->ang+4)&127); U16 l; if(!dx&&!dy){ NOTE(m,s); s++; n--; continue; }
        l=abs16(dx); { U16 k=abs16(dy); if(k>l) l=k; }
        if(d<=8&&l>=7*64&&l<=15*64){ SEG *w=q+a++; NOTE(m,s); NOTE(m,s+1); w->x=s->x+(dx>>1); w->y=s->y+(dy>>1); w->ang=(s->ang+(d>>1)-2)&127; w->vue=0; W6(w)=0x100; s+=2; n-=2; continue; } }
      z[b++]=*s++; n--; }
#ifdef REFC
    for(n=0;n<a;n++) D(&IM[IM_PAIRE+(las[i].image>>2)-18],q+n,A_SPR); for(n=0;n<b;n++) D(m,z+n,A_SPR);
#else
    if(a) anime_segs(&IM[IM_PAIRE+(las[i].image>>2)-18],q,a); if(b) anime_segs(m,z,b);
#endif
  } }
#else
const IMG *const PAIRE_IM=&IM[IM_PAIRE]-18; void anime_lasers(void);   /* affiche_a.s */
#endif
/* debris en trop : quand la table ou une ligne se remplit, certains (toujours les memes, d'apres leur place) ne sont plus montres, au lieu de clignoter tous. Le retour attend 64 images calmes */
U8 lourde; FUMP fum_place[30];   /* lourde : l'image precedente a pris trop de temps (main.c) : 1 un peu, 2 beaucoup */
static U8 moins,repos,allege,calme,ligne,ligne_e; static const SPR *fin_e;   /* ligne : une ligne deborde ; ligne_e : elle deborde rien qu'avec ce qui passe avant les armes et les debris */
#define REPOS 16   /* images calmes avant de remontrer */
extern U16 exp_court;
static void regule(void){ static const U8 M[3]={0,4,12}; U16 l=satfin-satp,v=l<12?2:l<26||ligne?1:0; if(lourde>v) v=lourde; if(v>=allege){ allege=v; calme=64; } else if(!--calme){ allege--; calme=64; } deb_masque=M[allege];
  /* le calcul seul : bouts d'explosion et impacts, la moitie puis les trois quarts ; retour apres 64 images calmes (56 octets par ennemi, 12 par impact) */
  if(lourde>=moins){ moins=lourde; repos=REPOS; } else if(!--repos){ moins--; repos=REPOS; } ecl_masque=M[moins]; eto_masque=moins*2+(moins>>1<<1); fum_masque=moins?moins==1?6:14:0;   /* etoiles (26 octets) : 0, 2, 6 ; fumees : bits des places a cacher, par quatre */ bout_masque=M[exp_court&&allege>moins?allege:moins]<<1;
  gros_masque=allege|moins?2:0; }   /* gerbes d'explosions des gros vaisseaux (4 a 6 sprites chacune, jusqu'a 9 a la fois) : la moitie, des que c'est charge */
U16 perdus0; U8 plein_g; DEB *plein_d; static U8 tour_g=NENN/4-1; static DEB *tour_d;
/* une ligne de l'ecran depasse 320 points ou 20 sprites ? Vu une image sur huit, sur une ligne sur huit (une piece de 8n lignes en coupe n).
   Un mot par ligne : largeur en cases (bits 0-8) et nombre (bits 9-15). Inutile si la table est pleine : l'ordre tourne deja. */
void compte_lignes(const SPR *s,const SPR *f,U32 *z);
static void lignes_ajoute(const SPR *s,const SPR *f,U32 *z){
#ifndef REFC
  if(s<f) compte_lignes(s,f,z);
#else
  U16 *p; for(;s<f;s++){ U16 t=s->tl>>8,v; p=(U16*)((U8*)z+(((U16)(s->y+3)>>2)&126)); v=512+1+(t>>2&3);
    switch(t&3){ case 3: *p+++=v; case 2: *p+++=v; case 1: *p+++=v; default: *p+=v; } }
#endif
}
static U8 lignes_test(const U32 *z){ const U16 *p=(const U16*)z+17; U16 i; for(i=25;i;i--,p++) if(*p>=21*512||(*p&511)>40) return 1; return 0; }
static void lignes_pleines(void){ static U32 z[34]; const SPR *f=satp; U16 i;
  ligne=ligne_e=0; if(f-sat<14) return;
  for(i=0;i<34;i++) z[i]=0;
  lignes_ajoute(sat,fin_e,z); if(lignes_test(z)){ ligne=ligne_e=1; return; }
  if(f<satfin){ lignes_ajoute(fin_e,f,z); ligne=lignes_test(z); } }
static U8 groupe_suivant(U8 g){ U16 i; const U32 *o=(const U32*)occ; for(i=0;i<NENN/4;i++){ g=g?g-1:NENN/4-1; if(o[g]!=0xFFFFFFFF) break; } return g; }
#ifdef REFC
#define anime_ennemis ennemis_c   /* memes noms en assembleur, toujours lies */
#define anime_debris debris_c
void anime_ennemis(U32 haut,U32 bas){ U16 i=haut*4+4; ENN *e=enn+i; while(i>bas*4){ U16 vif=A_SPR; i--; e--;
    if(occ[i]!=0xFF){ if(e->f1&0x80&&e->touche&1){ e->touche=(e->touche|2)&~1; vif=A_VIF; } else e->touche&=~2; if(e->f1&0x126) anime_compose(e,vif); else if((im(e->img)==&IM[IM_GROS]||(im(e->img)==&IM[IM_MOY]&&e->op<0xB0))&&e->f1==0x2000&&i&gros_masque){ note(im(e->img),e); vue_anim(im(e->img),&e->ang); } else if(im(e->img)>=&IM[IM_BOUT]&&im(e->img)<&IM[IM_BOUT+2]&&(U16)(U32)e&bout_masque){ note(im(e->img),e); vue_anim(im(e->img),&e->ang); } else DF(im(e->img),e,vif) }
    if(!(i&3)&&satp>=satfin&&plein_g==0xFF) plein_g=i>>2; } }
void *anime_debris(void *q,const IMG *const *t,void *fin){ DEB *d=q,*r=0; for(;d!=fin;d=d->suiv){ if((U16)(U32)d&deb_masque){ note(t[d->img],d); vue_anim(t[d->img],&d->ang); r=d; continue; } D(t[d->img],d,A_SPR); if(satp>=satfin&&!plein_d) plein_d=d; r=d; } return r; }
#endif
void jeu_fondu(void){ if(fondupas){ S16 f=fondu+fondupas; if(f>fondumax){ f=fondumax; fondupas=0; } else if(f<fondumin){ f=fondumin; fondupas=0; } fondu=f; } }
static void anime_armes(void){ TIR *t; LAS2 *m;
  for(m=las2;m<las2+5;m++) if(m->e>=0) D(IMT[21],m,A_SPR);
#ifdef REFC
  if(allege){ for(t=tir+NTIR-1;t>=tir;t--) if(t->img>=0&&t->img!=0x40) D(IMT[t->img>>1],t,A_SPR); anime_lasers(); }
  else { anime_lasers(); for(t=tir+NTIR-1;t>=tir;t--) if(t->img>=0&&t->img!=0x40) D(IMT[t->img>>1],t,A_SPR); }
#else
  if(allege){ anime_tirs(); anime_lasers(); } else { anime_lasers(); anime_tirs(); }
#endif
}
/* ---- grosses explosions au plan A, calees sur ses cases (4 points d'ecart au plus) ; elles prennent les tuiles du cache des sprites. Celles qui se chevauchent, touchent un bord
   ou depassent MAXCASB cases restent des sprites ; une explosion entree au plan y reste. Au-dessus des ennemis, sous les tirs et le vaisseau (exp_devant). */
/* ---- corps d'un boss au plan A : immobile depuis trois images et cale sur les cases comme prevu (gen/sprites.py). Il est prioritaire ; tout ce qui passe devant lui aussi (exp_devant).
   Dans son rectangle, les boulettes restent des sprites (bplan) et les etoiles et fumees ne sont pas posees (corps_filtre). La carte n'est ecrite qu'aux changements (montre, main.c). */
U16 corps_on,corps_coul,corps_pos,*corps_t,corps_bx=0x4000,corps_by,corps_bl,corps_bh; ENN *corps_pl,*corps_e; SPR *corps_s; static S16 corps_x,corps_y; static U16 corps_n; U16 corps_tu;
static void corps_prepare(void){ ENN *e=corps_e; const IMG *m; const CORPS *c; U16 i,t; S16 x,y,cx,cy,px,py; corps_pl=0; corps_bx=0x4000; if(!corps_on||!e) return;
  if(texte_n||bilan!=0xFF||!niveau||occ[PLACE(e)]==0xFF||e->f1&0x26){ corps_n=0; return; }
  { const ENN *p=e; while(p->f1&0x100){ p=p->parent; if(p->id!=e->id){ corps_n=0; return; } } } corps_coul=0x4000; posabs(e,&px,&py);   /* accroche a un parent au debut du combat */ m=im(e->img); for(c=CORPS_T,i=0;i<NCORPS&&c->num!=m->num;i++) c++; if(i==NCORPS){ corps_n=0; return; }
  x=(S16)(px-m->ax)>>6; y=(S16)(py-m->ay)>>6; if(x!=corps_x||y!=corps_y){ corps_x=x; corps_y=y; corps_n=0; return; } if(corps_n<3){ corps_n++; return; }
  if((x&7)!=c->ox||(y&7)!=c->oy) return; cx=x>>3; cy=y>>3; if(cx<0||cx+(S16)c->l>28||cy<-1||cy+(S16)c->h>25) return;
  t=bl[c->bloc].tuile; if(!t){ t=loge(c->bloc); if(!t) return; } bl[c->bloc].vu=temps; if(bl[c->sprite].tuile) bl[c->sprite].vu=temps;   /* les sprites restent prets pour quand il repart */
  if(corps_tu!=t+(i<<11)){ const U16 *s=c->c; U16 *d=corps_t; corps_tu=t+(i<<11); for(i=192;i;i--,d++){ U16 v=*s++; *d=v==0xFFFF?0:0xC000+t+v; } }
  corps_pl=e; corps_s=0; corps_pos=0x4000+((cy&31)<<6)+(cx<<1); corps_bx=(cx<<3)-8; corps_bl=(c->l<<3)+8; corps_by=(cy<<3)-8; corps_bh=(c->h<<3)+8; }
static void corps_filtre(U16 n){ CASE *o=etocp+n; U16 k=neto-n,b=corps_pos,l=corps_bl-8,h=(corps_bh-8)<<3; if(corps_by&0x8000&&corps_by!=0xFFF8){ b=0x4000+(b&63); h-=64; }   /* rangee -1 : jamais une etoile */
  l>>=2; for(;k;k--,o++){ U16 d=o->hi-b; if((d&63)<l&&d<h) o->hi=0x4000+56; } }
const IMG *const RAY_IM=&IM[IM_RAYON]; U16 ray_on; SPR *ray_a; U16 ray_v,ray_c,ray_l; SEG ray_s,ray_o;   /* laser.002 : segments groupes (anim_ray) ; main.c met ray_on */
U16 exp_on,exp_ok,exp_tout,exp_n,exp_c; struct { ENN *e; const U8 *o; } exp_l[MAXEXP]; typedef struct { S16 a,b,c,d; } EXPC;
#define EXP_XY(m,e,x,y) S16 x=((S16)(e->x-m->ax)>>6)+4,y=((S16)(e->y-m->ay)>>6)+4;
/* boulettes et explosions ne vont pas ensemble au plan : pendant les boss ou au-dela de 20 boulettes, les boulettes ; jusqu'a ce qu'il en reste 8, sinon les explosions s'il y en a */
#ifndef EXP_D1
#define EXP_D1 (32<<6)
#define EXP_D2 (48<<6)
#define EXP_FIN 3
#endif
static U8 bal_prio;
/* impacts des tirs : dessines les premiers, donc jusqu'a 31 a la fois devant un boss, qui perdait ses morceaux a leur place (boss 2 : une image sur trois). Pendant les boss et les ecrans charges,
   au plus ecl_max par bande de 8 lignes ; les plus anciens s'eteignent plus tot (oracle/releve_sat.py, options.py) */
U16 ecl_court,ecl_max; U8 *ecl_b;
static void prio(void){ const BAL *b; U16 n=0; if(!bal_pret){ bal_prio=0; return; } if(f1709){ bal_prio=1; return; } for(b=balact;b&&n<20;b=b->suiv) n++; if(n>=20) bal_prio=1; else if(n<=8) bal_prio=0; }
/* ---- pieces de decor qui descendent (volets du niveau 4, structure du niveau 3) : cases du plan A en priorite basse, donc derriere tous les sprites (gen/sprites.py : un jeu de cases par
   decalage). vol_l[0..vol_n[ : au plan ; la suite jusqu'a vol_c : montrees en sprites, candidates pour l'image suivante (anim_volet). vol_t : cases prises, un bit par colonne.
   Ce qui passe derriere une piece (sprites poses apres elle) : ses cases deviennent prioritaires la, et les sprites de devant aussi (vol_fin). */
#define MAXVOL 18   /* comme dans affiche_a.s */
typedef struct { U16 e,o; const VOLV *v; U16 coul,d,pos,img,x,r; } VOLP;   /* 20 octets : adresses basses de l'ennemi, de son occ, du rang dans la table des sprites ; d : case du coin dans le plan A (rang -4 a 24) ; img, x : pour voir s'il a change ; r : rang de VOL_R */
U16 vol_on,vol_n,vol_c,bal_max=BALPLAN; U16 vol_tu,vol_nc; VOLP vol_l[MAXVOL+1],*vol_p=vol_l,*vol_f; U32 vol_t[27];
const U32 BIT[33]={1,2,4,8,16,32,64,128,256,512,1024,2048,4096,8192,16384,32768,65536,131072,262144,524288,1048576,2097152,4194304,8388608,16777216,33554432,67108864,134217728,268435456,536870912,1073741824,0x80000000,0};
#define VOL_CY(d) ((S16)((d)-0x4000)>>6)
static inline void vol_bits(U32 *t,U16 d,const VOLV *v){ const U32 *z=&BIT[(d&63)>>1]; U32 b=z[v->l]-*z; S16 r=VOL_CY(d),f=r+v->h; if(r<0) r=0; if(f>25) f=25; t+=r; for(f-=r;f>0;f--) *t++|=b; }
U16 vol_boucle(U16 n,U16 anciennes); CASE *vol_pose(CASE *o); U16 vol_bloc;   /* affiche_a.s ; vol_bloc : bloc de tuiles a loger */
static __attribute__((noinline)) void vol_prepare(void){ U16 c=vol_c,a=vol_n; if(a){ U32 *z=vol_t; U16 i; for(i=9;i;i--){ *z++=0; *z++=0; *z++=0; } } vol_n=vol_c=vol_nc=0; bal_max=BALPLAN; vol_p=vol_l; vol_l[0].e=c?vol_l[0].e:0;
  if(!c||!vol_on||texte_n||bilan!=0xFF||corps_pl||!niveau){ vol_l[0].e=0; return; }
  if(vol_bloc){ U16 t=bl[vol_bloc].tuile; if(!t){ t=loge(vol_bloc); a=0; } if(!t){ vol_l[0].e=0; return; } bl[vol_bloc].vu=temps; vol_tu=t; }
  c=vol_boucle(c,a); vol_n=vol_c=c; vol_l[c].e=0; vol_f=vol_l+c; if(258-vol_nc<bal_max) bal_max=258-vol_nc; }
static void exp_devant(SPR *a,SPR *b);
SPR *vol_touche(SPR *a,SPR *f,const U32 *t);   /* premier sprite de a a f qui couvre une case de t, ou 0 (affiche_a.s) */
static void vol_cases(U32 *H,const U32 *T,const SPR *s){ U16 t=s->tl; S16 x=s->x-128,z,r=(s->y-140)>>3,f=(s->y-140+(((t>>8&3)+1)<<3)-1)>>3; U32 b; z=(x+(((t>>10&3)+1)<<3)-1)>>3; x>>=3; if(x<0) x=0; if(z>31) z=31; if(r<0) r=0; if(f>24) f=24; b=BIT[z+1]-BIT[x]; for(;r<=f;r++) H[r]|=T[r]&b; }
#ifdef ESSAI
SPR *arm_a,*arm_b;
#endif
/* les ennemis poses apres une piece passent derriere elle ; ni les armes, ni les debris (eclats de 8 points, trop chers a verifier) */
static __attribute__((noinline)) void vol_fin(void){ U32 *T=(U32*)texte,*H=T+27; U8 *B=(U8*)(H+27); SPR *s,*p=0,*f=(SPR*)fin_e; U16 i,h=0,n=vol_n; CASE *o=etocp+neto; VOLP *q;
  for(q=vol_l,i=n;i;i--,q++) if(q->pos&&(!p||HAUTE(SPR,q->pos)<p)) p=HAUTE(SPR,q->pos);
  if(p){ U16 k=0;
    for(s=p;s<f&&(s=vol_touche(s,f,vol_t));s++){ h|=1; for(;k<n&&(!vol_l[k].pos||HAUTE(SPR,vol_l[k].pos)<=s);k++) if(vol_l[k].pos) vol_bits(T,vol_l[k].d,vol_l[k].v);   /* pieces posees avant lui : dans l'ordre de la liste, sauf quand la table deborde (ordre tourne) */
      if(vol_touche(s,s+1,T)){ vol_cases(H,T,s); B[s-sat]=1; h=3; } } }
  if(h&2) for(s=sat;s<satp&&(s=vol_touche(s,satp,H));s++) if(!B[s-sat]) exp_devant(s,s+1);
  if(!(h&2)) o=vol_pose(o); else for(q=vol_l,i=n;i;i--,q++){ const VOLV *v=q->v; S16 cy=VOL_CY(q->d),a=cy<0?-cy:0,z=v->h; const U32 *c; U16 j; U32 d=(U32)q->d<<16|(U16)(q->coul+vol_tu); if(z+cy>25) z=25-cy;
    c=v->c+v->deb[a]; j=v->deb[z]-v->deb[a]; for(;j;j--,o++){ U32 w=*c+++d; U16 g=(U16)(w>>16)-0x4000; if(H[g>>6]&BIT[(g&63)>>1]) w|=0x8000; *(U32*)o=w; } }
  neto=o-etocp; if(h){ U32 *z=(U32*)texte; for(i=54+20;i;i--) *z++=0; } }
/* etoiles et fumees passent derriere : pas dans les cases prises */
static __attribute__((noinline)) void vol_filtre(U16 n){ CASE *o=etocp+n; U16 k=neto-n; for(;k;k--,o++){ U16 g=o->hi-0x4000; if(*(const U32*)((const U8*)vol_t+(g>>4&0x7C))&*(const U32*)((const U8*)BIT+((g&62)<<1))) o->hi=0x4000+56; } }
/* explosions abregees quand l'ecran est charge (exp_court, mis par main.c) : une explosion presque recouverte par une autre, au moins aussi grosse et pas plus vieille, n'est plus montree,
   et ne revient jamais : pas de clignotement. exp_d : places des explosions montrees a l'image d'avant (bit 7 : au plan A, gratuite, donc jamais cachee) ; exp_h : un bit par place cachee.
   Les codes B0 a B6 et les gerbes n'ont pas de contact avec le joueur */
U16 exp_court,exp_dn,exp_hn,exp_dv; /* exp_hn : une au moins est cachee ; exp_dv : ecran charge, noter les explosions montrees */ U8 exp_h[16] __attribute__((aligned(4))),exp_d[24]; U16 exp_dist[3]={0,EXP_D1,EXP_D2},exp_fin=EXP_FIN;
U16 exp_vieux(const IMG *a,const IMG *b);   /* affiche_a.s : retire de exp_h les places vides ou dont l'image n'est plus une explosion de a a b, ou qui recommence (vue et b6 nuls) ; rend 1 s'il en reste */
static void exp_tri(void){ U16 i,j,n=exp_dn,D=exp_dist[allege]; exp_dn=0; exp_dv=exp_court&&allege; if(!exp_court) return;
  if(exp_hn) exp_hn=exp_vieux(&IM[IM_MOY],&IM[IM_GROS]);   /* finie, ou une autre a pris la place */
  /* d'abord un releve de celles qui sont encore la (occ, image), puis les comparaisons deux a deux, dans l'ordre */
  if(D&&n){ struct EXPT { const IMG *m; S16 x,y; U16 vue; U8 k,cand; } T[24],*a=T,*b,*fin; U16 D2=D+D; const IMG *lo=&IM[IM_MOY],*hi=&IM[IM_GROS]; U8 *o=exp_d;
    for(;n;n--){ U16 k=*o++,q=k&0x7F; const ENN *e; const IMG *m; if(occ[q]==0xFF) continue; e=&enn[q]; m=im(e->img); if(m<lo||m>hi) continue;
      a->m=m; a->x=e->x; a->y=e->y; a->vue=e->vue; a->k=k; a->cand=!(k&0x80||e->f1&0x126||(e->f1!=0x2000&&(U8)(e->op-0xB0)>6)); a++; }
    fin=a; for(a=T;a<fin;a++) if(a->cand){ const IMG *m=a->m; S16 x=a->x-D,y=a->y-D; U16 v=a->vue;
      if(allege==2&&v>=exp_fin) goto cache;
      for(b=T;b<fin;b++) if((U16)(b->x-x)<=D2&&(U16)(b->y-y)<=D2&&b->m>=m&&b->vue<=v&&b!=a) goto cache;
      continue;
     cache: exp_h[a->k>>3]|=1<<(a->k&7); exp_hn=1; a->m=0; } } }
static void exp_prepare(void){ EXPC k[MAXEXP]; U16 i,j,n=0,t=0; exp_ok=exp_on&&!corps_pl&&niveau&&niveau!=6&&!bal_prio&&!texte_n&&bilan==0xFF; exp_tout=allege;
  if(exp_ok) for(i=0;i<exp_c;i++){ ENN *e=exp_l[i].e; const IMG *m; const EXPI *q; EXPC *c=&k[n]; if(*exp_l[i].o==0xFF||e->f1&0x126) continue; m=im(e->img); if(m<&IM[IM_MOY]||m>&IM[IM_GROS]) continue; q=&EXP_I[m->num-IM_MOY];
    { EXP_XY(m,e,x,y) c->a=(x+q->x0)>>3; c->b=(x+q->x1)>>3; c->c=(y+q->y0)>>3; c->d=(y+q->y1)>>3; } if(c->a<0||c->b>28||c->c<0||c->d>25||t+q->max>MAXCASB||t+q->max+vol_nc>258) continue;
    if(vol_n){ U32 b=BIT[c->b]-BIT[c->a]; S16 r=c->c; while(r<c->d&&!(vol_t[r]&b)) r++; if(r<c->d) continue; }   /* une case, une tuile */
    for(j=0;j<n;j++) if(c->a<k[j].b&&k[j].a<c->b&&c->c<k[j].d&&k[j].c<c->d) break; if(j<n) continue;
    t+=q->max; exp_l[n++]=exp_l[i]; }
  exp_n=exp_c=n; }
static void exp_pose(void){ U16 i,n=exp_n; CASE *o=etocp+neto; for(i=0;i<n;i++){ const ENN *e=exp_l[i].e; const IMG *m=im(e->img); const EXPI *q=&EXP_I[m->num-IM_MOY]; const EXPV *v=&EXP_V[q->vue+(e->vue>q->nv?q->nv:e->vue)]; struct BLV *b=(struct BLV*)((U8*)bl+v->bloc4);
    U16 t=b->tuile,c; U32 d; const U32 *z=v->c; if(!t){ t=loge(v->bloc4>>2); if(!t){ aff_manques++; continue; } } b->vu=temps;
    { EXP_XY(m,e,x,y) x=(x+v->ox)>>3; y=(y+v->oy)>>3; d=(U32)(0x4000+(y<<6)+(x<<1))<<16|(U16)(0xC000+t); }
    for(c=v->n;c>=8;c-=8){ U32 *w=(U32*)o; *w++=*z+++d; *w++=*z+++d; *w++=*z+++d; *w++=*z+++d; *w++=*z+++d; *w++=*z+++d; *w++=*z+++d; *w++=*z+++d; o=(CASE*)w; }
    for(;c;c--) *(U32*)o++=*z+++d; }
  neto=o-etocp; }
/* les sprites de a a b passent devant ces cases ; pas ceux qui touchent le panneau, que sa fenetre doit couvrir */
static void exp_devant(SPR *a,SPR *b){ for(;a<b;a++) if((a->y>340||a->y+(((*(U8*)&a->tl&3)+1)<<3)<=340)&&(a->x<=352-32||a->x+((((*(U8*)&a->tl)>>2)&3)<<3)<=352-8)) *(U8*)&a->attr|=0x80; }   /* ni ceux de la ligne 212 : leurs restes passeraient devant le noir de la ligne 11 */
void jeu_anime(void){ FONDE fonds[MAXFOND+1]; U8 charge; SPR *dev,*finarm; U16 i,a,nb; ENN *e; BAL *b; DEB *d; ECL *c; TIR *t; LAS2 *m; PUC *p; ETO *z; S16 x,y;
  jeu_fondu();
  if(defchg){ vitdef=defnouv; defchg=0; }
  aff_debut(); corps_prepare(); vol_prepare(); prio(); exp_tri(); exp_prepare();
  if(f1707&0x80||f170a&0x40){ SEG f={0x1C00,0x1900,0,0,1,0}; D(&IM[IM_FIN],&f,A_SPR|0x8000); }           /* 11D0 : GAME OVER, le dernier dessine, donc devant */
#ifndef REFC
  if(niveau&&niveau!=6&&balact){ bal_plan=bal_pret&&(bal_prio||!exp_n)&&!texte_n&&bilan==0xFF;   /* textes : dans le plan A, les boulettes restent alors des sprites ; DEMO PLAY et GAME OVER : sprites prioritaires, devant les boulettes du plan */
    anime_balles(balact,IMB); }
  nb=neto;
#else
  if(niveau&&niveau!=6) for(b=balact;b;b=b->suiv) D(*(const IMG*const*)((const U8*)IMB+(b->type<<1)),b,A_SPR);
#endif
#ifndef REFC
  if(eclact){ U32 z[7]; ecl_max=0; if(ecl_court&&(f1709||allege)){ U16 i; for(i=0;i<7;i++) z[i]=0; ecl_b=(U8*)z; ecl_max=f1709?4:6; } anime_eclairs(eclact,IME); }
#else
  for(c=eclact;c;c=c->suiv) if((c->type&15)<5&&(U16)(U32)c&ecl_masque){ note(&IM[IM_ECL0+(c->type&15)],c); vue_anim(&IM[IM_ECL0+(c->type&15)],(U8*)c+4); } else D(&IM[IM_ECL0+(c->type&15)],c,A_SPR);
#endif
  if(f1708&1&&(!jou.invinc||(jou.invinc&7)>=3)){ if(jou.mort) D(&IM[IM_MORT],&jou,A_SPR) else { S16 r=jou.roulis; jou.vue=r>=0x20?4:r>=0x10?3:r>=-0x10?0:r>=-0x20?1:2;
      D(&IM[IM_VAIS],&jou,(jou.bouclier&1&&!((image>>1)&3))||(f170a&0x10&&image&8)?A_VIF:A_SPR); }
    if(f170a&8){ flamme.x=jou.x; flamme.y=jou.y+0x700; if(!flamme.ang&&flamme.vue==2) flamme.ang=1; D(&IM[flamme.ang?IM_HUN0:IM_HUN1],&flamme,A_SPR); } }
  charge=allege!=0&&niveau!=4; /* niveau 4 : les volets (tekkotu) sont des ennemis, les tirs passent devant */ if(!charge) anime_armes();   /* ecran charge : les ennemis d'abord, ce qui manque est un bout de tir et non un vaisseau qui clignote */
  for(p=pucact;p;p=p->suiv){ SEG q; q.x=p->x; q.y=p->y; q.ang=p->ang; q.vue=p->vue; q.b7=reste[0]; q.b6=reste[1]; D(im(p->img),&q,A_SPR); reste[0]=q.b7; reste[1]=q.b6; }
  dev=satp;
  fond_p=0; if(charge){ for(i=0;i<MAXFOND;i++) fonds[i].e=1; fonds[MAXFOND].e=0; fond_p=fonds; }
  if(!niveau) tour_g=NENN/4-1;   /* ouverture : rien ne deborde (film.py), ordre de l'original */
  { U16 p0=perdus0=aff_perdus; U8 g=tour_g; plein_g=0xFF; anime_ennemis(g,0); if(g<NENN/4-1) anime_ennemis(NENN/4-1,g+1);
    fin_e=satp; tour_g=aff_perdus==p0?ligne_e?groupe_suivant(g):NENN/4-1:plein_g!=g?plein_g:g?g-1:NENN/4-1; }
  if(corps_pl) dev=corps_s?corps_s:(SPR*)fin_e;
  if(exp_n||corps_pl) exp_devant(sat,dev);
  dev=satp; if(charge){ anime_armes(); if(exp_n||corps_pl) exp_devant(dev,satp); } finarm=satp; if(charge){ FONDE *z=fond_p; fond_p=0; fond_pose(fonds,z); }
  if(exp_n) exp_pose();
  regule(); if(debact){ U16 p0=perdus0=aff_perdus; DEB *s=tour_d; if(s){ for(d=debact;d&&d!=s;d=d->suiv); s=d; } if(!s) s=debact;
    plein_d=0; d=anime_debris(s,IMD,0); reste[0]=d->b7; reste[1]=d->b6; if(s!=debact) anime_debris(debact,IMD,s);
    tour_d=aff_perdus==p0?0:plein_d!=s?plein_d:s->suiv; } else tour_d=0;
  for(c=eclact;c;c=c->suiv) if(!c->suiv){ reste[0]=c->b7; reste[1]=c->b6; }
#ifdef ESSAI
  { extern SPR *arm_a,*arm_b; arm_a=dev; arm_b=finarm; }
#endif
  if(vol_n){ vol_fin(); nb=neto; }
#ifdef REFC
  for(z=etoact;z;z=z->suiv){ if((U16)(U32)z&eto_masque) continue; U16 l=z->y>>6; if(l>=200) continue; if(decor_carte&&!(f1707&0x20)){ U16 h=decor_ligne((U16)(199-l+defilpx)>>3)*28+(z->x>>9); if(decor_carte[h&0x7FFF]&0x1000) continue; } note_etoile(z->img,z->x,z->y); aff_etoile(z->img,z->x,z->y); }
#else
  eto_fin=etocp+MAXETO-2; { U16 q=eto_masque; if(neto>MAXCASB&&!q) eto_masque=2; if(eto_du==2){ eto_du=0; etoiles_tour(eto_masque,1,ETO_CY,0); } anime_etoiles(); eto_masque=q; }   /* seules les boucles allegees regardent eto_fin */
#endif
#ifdef REFC
  for(t=tir+35;t<tir+65;t++) if(t->img==0x40){ const IMG *m_=IMT[0x20]; U16 v,x_,y_,k; note(m_,t); v=vue_anim(m_,&t->ang); if(fum_masque>>((t-tir-35)&3)&1) continue; x_=(((S16)(t->x-m_->ax)>>6)+2)>>2; y_=(((S16)(t->y-m_->ay)>>6)+2)>>2; if(x_>=54||y_>=48||neto>MAXETO-4) continue;
    const U16 (*f)[2]=FUMEE[(v<<2)|((y_&1)<<1)|(x_&1)]; for(k=0;k<4&&f[k][0]!=0xFFFF;k++){ etocp[neto].hi=0x4000+((y_>>1)<<6)+(x_&~1)+f[k][1]; etocp[neto++].tuile=f[k][0]+fum_tuile; } }
#else
  anime_fumees(); if(corps_pl) corps_filtre(nb); if(vol_n) vol_filtre(nb);
#endif
  if((image&7)==5) lignes_pleines();   /* loin des images 0 et 1 sur 8 (etoile neuve, rangee du decor), et une image impaire : les ennemis tirent aux paires */
  a=(cad30?VITEF[vitdef]:VITEF[vitdef]>>1)+defacc; defpas=0; if(a>=8){ defpas=a>>3; a&=7; } defacc=a; defilpx+=defpas; position+=defpas; image++; }

/* FRAME RATE 30 (0E7D) : la logique tourne a chaque image, une sur deux n'est pas dessinee ; animations et defilement avancent du double sur l'autre */
void jeu_passe(void){ jeu_fondu(); image++; }
/* 0C61 */
void jeu_partie(void){ U16 i; jou.b58=0xFF; jou.score=0; jou.arme=0; jou.sub=-1; if(rang==10){ jou.arme=6; jou.sub=3; } jou.tarme=jou.tsub=0; jou.vies=2; jou.bouclier=jou.cpt5c=0; jou.bonus=2; jou.extend=30000;
  for(i=0;i<NTIR;i++) tir[i].img=-1; jou.bombes=3; cpt4ced=1;
  for(i=0;i<8;i++){ jou.dep[i*2]=(TRIG[i*32]*5)>>1; jou.dep[i*2+1]=(TRIG[i*32+1]*5)>>1; } jou.dep[16]=jou.dep[17]=0; }
/* 0868 a 08A4 : armes de depart selon le niveau (07E3, 07ED, 07F7) */
void jeu_armes(U16 n){ static const U8 T[8][3]={{0,0xFF,0},{0,0xFF,0},{0,1,1},{1,1,0},{0,2,2},{0,2,2},{0,0,0},{0,3,2}};
  if(rang!=10&&n<8){ jou.arme=n-1; if((U8)jou.arme>6) jou.arme=6; jou.tarme=T[n][0]; jou.sub=T[n][1]; jou.tsub=T[n][2]; if(n==7) jou.vies=0xFF; } }
/* 0A64 a 0AA2 : CONTINUE, YES : nouvelle partie sur place */
void jeu_reprend(void){ S16 x=jou.x; jeu_partie(); jou.vue=0; W6(&jou)=0x100; jou.roulis=0; jou.mort=0; jou.bombe=0; if(niveau!=6){ jou.b56&=4; jou.rate=0; jou.puces52=jou.puces53=0; jou.bonus2=0; }
  jou.x=x; jou.cibley=0x2D00; jou.y=0x3980; jou.invinc=0xB4; jou.b56|=0x87; f1708|=1; fondupas=10; fondumax=0x3E8; }
/* ABEB, ACFB, AD16, AD5A, A5CF */
void jeu_niveau(U16 n){ U16 i; finale=0; texte_efface(); niveau=n; txt_jeu=n==6; partie=0; f170a=f170b=f1709=0; image=0; defilpx=position=defacc=0; lignes_debut(); vitdef=1; defchg=0; bilan=0xFF; aniv=cad30?8:4; message=0;
  jou.vue=0; W6(&jou)=0x100; jou.x=0x1C00; jou.y=0x2800; jou.cibley=-1; jou.invinc=0; jou.roulis=0; jou.mort=0; jou.bombe=0;
  if(n!=6){ jou.b56&=4; jou.rate=0; jou.puces52=jou.puces53=0; jou.bonus2=0; fondumin=0; fondumax=0x3E8; }
  for(i=0;i<NTIR;i++) tir[i].img=-1; for(i=0;i<5;i++){ las[i].tete=-1; las2[i].e=-1; }
  corps_pl=corps_e=0; vol_c=vol_n=vol_bloc=0; exp_dn=exp_hn=exp_dv=0; for(i=0;i<16;i++) exp_h[i]=0; corps_n=corps_tu=0; tour_g=NENN/4-1; ligne=ligne_e=0; fin_e=sat; allege=0; calme=1; deb_masque=0; moins=0; repos=1; bout_masque=ecl_masque=gros_masque=eto_masque=fum_masque=0; tour_d=0; listes_ecl(); listes_eto(); listes_deb(); listes_puc(); listes_balles(); nid=1; for(i=0;i<8;i++) hpos[i]=-1;
  for(i=0;i<30;i++){ fum_place[i].x=fum_place[i].y=-0x8000; fum_place[i].base=0xFFFF; } lourde=0;
  jeu_donnees(n); if(simple&&n){ pat[130]=&IM[IM_MOY]; pat[131]=&IM[IM_MOY+1]; }   /* EFFECT SIMPLE (48BB) : les grandes explosions prennent l'image de la taille en dessous */
  for(i=0;i<NENN;i++){ occ[i]=0xFF; enn[i].fiche=enn[i].script=DAT; } apnum=0; ncib=0; for(i=0;i<NENN;i++){ est_cib[i]=0; if(enn[i].f2&0x2000) cible(&enn[i]); } motifs(); vitbal=RANGBAL[rang>>1]; }
/* ---- classement (3B11 et 3B61 : valeurs du programme ; HI_SCORE.DAT, joint a l'archive, porte les parties d'un joueur) */
#define CO_JIN(n1,n2,n3,n4,n5,n6) {{100000,"CO2",n1},{90000,"JIN",n2},{80000," A ",n3},{70000," B ",n3},{60000,"AAA",n4},{50000,"C2O",n4},{40000,"KOT",n5},{30000,"SUJ",n5},{20000,"IN ",n6},{10000,"   ",n6}}
SCORE scores[2][10]={CO_JIN(255,5,4,3,2,1),CO_JIN(0,0,0,0,0,0)},*classe=scores[0];
/* 3D21 : rang du score (strictement plus grand), 0xFF s'il n'entre pas. Le nom garde les lettres de la ligne poussee jusqu'a la saisie */
U16 classe_entre(void){ U16 i,k; jou.b58=0xFF; for(i=0;i<10&&jou.score<=classe[i].score;i++); if(i==10) return 0xFF;
  for(k=9;k>i;k--) classe[k]=classe[k-1]; classe[i].score=jou.score; classe[i].niv=niveau; return jou.b58=i; }
/* 3EA8 a 3ED5 : plus un objet, 64 etoiles ; hors niveau 7, elles s'ecartent du centre et le decor revient au debut */
void saisie_debut(void){ U16 i; for(i=0;i<NTIR;i++) tir[i].img=-1; for(i=0;i<5;i++){ las[i].tete=-1; las2[i].e=-1; } listes_ecl(); listes_eto(); listes_deb(); listes_puc(); listes_balles(); nid=1; for(i=0;i<8;i++) hpos[i]=-1;
  for(i=0;i<64;i++) etoile(); if(niveau!=7){ etomode=3; etocx=0x1C00; etocy=0x1900; defilpx=0; } fondu=0; fondupas=30; fondumin=0; fondumax=1000; f1707|=0x20; }
void saisie_image(void){ U16 d=defilpx,p=position,a=defacc; etoiles(); jeu_anime(); defilpx=d; position=p; defacc=a; }
