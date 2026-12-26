#include "affiche.h"
#include "donnees.h"
CASE etoc[3][MAXETO],*etocp=etoc[0]; U16 netoc[3],etopage,neto,eto_tuile,fum_tuile,deb_masque,bout_masque,ecl_masque,gros_masque,eto_masque,fum_masque; CASE *eto_fin; U8 bal_plan; U16 bal_page,bal_tuile,bal_comp,bal_nc; U32 *bal_t[2],*bal_tp;
static SPR sats[2][MAXSPR+1]; static U8 tampon; SPR *sat=sats[0],*satfin=sats[0]+MAXSPR,*satp; U16 nspr; ENVOI envois[MAXENV]; U16 nenv,tuiles_env,aff_perdus,aff_manques,aff_evince,aff_budget=160; const U16 *decor_carte; const U16 *rangees[26]; U16 rangee_vue=0xFFFF;
/* cache : la memoire video des sprites est une suite de segments (ordre des adresses) ; le curseur avance et reprend ceux qui n'ont pas servi
   aux deux dernieres images. Un bloc = toutes les tuiles d'une vue. */
#define NSEG 200
typedef struct { U16 tuile,n,bloc,suiv; } SEGV;                   /* bloc : numero x 4, 0xFFFF si vide ; suiv : rang x 8, 0 a la fin */
SEGV sv[NSEG]; struct BLV bl[NBLOC]; static U16 curseur,libres; static U16 trop;   /* trop : taille deja refusee dans cette image */ U16 temps;   /* bl : place d'un bloc (0 : absent) et derniere image ou il a servi */
#define S(o) ((SEGV*)((U8*)sv+(o)))
#define B(b4) (*(__typeof__(&bl[0]))((U8*)bl+(b4)))
#ifdef ESSAI
JRN journal[400]; U16 njrn;
#endif
void aff_init(U16 premiere,U16 nombre){ U16 i; rangee_vue=0xFFFF; for(i=0;i<NBLOC;i++) { bl[i].tuile=0; bl[i].vu=0; } for(i=0;i<=MAXSPR;i++) sats[0][i].tl=sats[1][i].tl=i+1; bal_plan=0; bal_nc=0; for(i=1;i<NSEG;i++) sv[i].suiv=(i+1)<<3; sv[NSEG-1].suiv=0; sv[1].tuile=premiere; sv[1].n=nombre; sv[1].bloc=0xFFFF; sv[1].suiv=0; libres=16; curseur=8; temps=10; }
void aff_debut(void){ tampon^=1; satp=sat=sats[tampon]; satfin=sat+MAXSPR; trop=0xFFFF; nenv=0; if(++etopage==3) etopage=0; etocp=etoc[etopage]; neto=0; bal_nc=0; bal_page=tampon; tuiles_env=0; temps++;
#ifdef ESSAI
  njrn=0;
#endif
}
/* premiere suite de segments libres (ou plus servis depuis deux images) qui fait n tuiles, a partir de d ; 0 : aucune. affiche_a.s */
#ifdef REFC
static U16 cherche_place(U32 n,U32 d_){ U16 k=d_,d=d_,tot=0; while(k){ const SEGV *q=S(k); if(q->bloc!=0xFFFF&&(U16)(temps-B(q->bloc).vu)<2){ tot=0; d=k=q->suiv; continue; } tot+=q->n; if(tot>=n) return d; k=q->suiv; } return 0; }
#else
U16 cherche_place(U32 n,U32 d);
#endif
U16 loge(U32 b){ const BLOC *w=&BLOCS[b]; U16 n=w->n,d,t; SEGV *s,*q; if(n>=trop||nenv>=MAXENV||(tuiles_env&&tuiles_env+n>aff_budget)) return 0;
  d=cherche_place(n,curseur); if(!d){ d=cherche_place(n,8); if(!d){ trop=n; return 0; } }
  s=S(d); if(s->bloc!=0xFFFF){ B(s->bloc).tuile=0; aff_evince++; }
  while(s->n<n){ U16 k=s->suiv; q=S(k); if(q->bloc!=0xFFFF){ B(q->bloc).tuile=0; aff_evince++; } s->n+=q->n; s->suiv=q->suiv; q->suiv=libres; libres=k; }
  if(s->n>n&&libres){ U16 k=libres; q=S(k); libres=q->suiv; q->tuile=s->tuile+n; q->n=s->n-n; q->bloc=0xFFFF; q->suiv=s->suiv; s->suiv=k; s->n=n; }
  s->bloc=b<<2; t=s->tuile; bl[b].tuile=t; bl[b].vu=temps; curseur=s->suiv?s->suiv:8;
  { ENVOI *e=&envois[nenv++]; e->src=SPR_TUILES+w->pos; e->dst=t<<5; e->mots=n<<4; } tuiles_env+=n; return t; }
void aff_ferme(void){ static U16 fermes[2]={1,1}; U16 n,ferme=fermes[tampon]; netoc[etopage]=neto; nspr=satp-sat; n=nspr?nspr:1; if(!nspr){ sat[0].y=0; sat[0].x=1; sat[0].tl=1; } sat[ferme-1].tl=(sat[ferme-1].tl&0xFF00)|ferme; sat[n-1].tl&=0xFF00; fermes[tampon]=n; }
#ifdef REFC
/* meme travail que affiche_a.s, en C : reference des essais (oracle/verif.sh) */
void objet_c(const IMG *m,void *q,U16 attr){ S16 *z=q; U8 v=vue_anim(m,(U8*)q+4); S16 x=(S16)(z[0]-m->ax)>>6,y=(S16)(z[1]-m->ay)>>6; const VUE *w; const PIECE *p; U16 n,t;
  if(x>=272||y>=200||x<=-(S16)(m->l8<<2)-48||y<=-(S16)m->h-48) return;
  if(v>m->nv) v=m->nv; w=&m->vues[v]; n=w->n; if(!n) return; if(satp>=satfin){ aff_perdus+=n; return; } t=bl[w->bloc4>>2].tuile; if(!t){ t=loge(w->bloc4>>2); if(!t){ aff_manques++; return; } } bl[w->bloc4>>2].vu=temps;
  for(p=w->p;n;n--,p++){ S16 a=x+p->x,b=y+p->y; if(a<=96||a>=352||b<=108||b>=340) continue; if(satp>=satfin){ aff_perdus+=n; return; } satp->y=b; *(U8*)&satp->tl=p->taille; satp->attr=attr+t+p->tuile; satp->x=a; satp++; } }
#endif
#ifdef ESSAI
void note(const IMG *m,const void *p){ const U8 *a=p; if(m->num>=IM_PAIRE) return; U8 q[4]={a[4],a[5],a[6],a[7]}; if(njrn<400){ journal[njrn].x=((const S16*)p)[0]; journal[njrn].y=((const S16*)p)[1]; journal[njrn].num=m->num; journal[njrn++].v=vue_anim(m,q); } }
void note_etoile(U32 k,S32 x,S32 y){ if(njrn<400){ journal[njrn].x=x; journal[njrn].y=y; journal[njrn].num=IM_ETO0+k; journal[njrn++].v=0; } }
#endif
/* cas general (bords) et reference de anime_etoiles */
void aff_etoile(U32 k,S32 x_,S32 y_){ const IMG *m=&IM[IM_ETO0]; const U16 *t; CASE *o; U16 i,cx,cy; S16 x=x_,y=y_;
  x=((S16)(x-m->ax)>>6)+8; y=((S16)(y-m->ay)>>6)+8; if((U16)x>=232||(U16)y>=208||neto>MAXETO-2) return;      /* +8 : garde un decalage positif */
  o=etocp+neto; t=ETOILE[(k<<6)|((y&7)<<3)|(x&7)]; cx=(x>>3)-1; cy=(y>>3)-1;
  for(i=0;i<2;i++,t+=2){ U16 a=cx,b=cy; if(t[1]==0xFFFF) break; a+=t[0]>>1&31; b+=(t[0]-0x4000)>>6; if(a>=28||b>=25) continue; o->hi=0x4000+(b<<6)+(a<<1); o->tuile=t[1]+eto_tuile; o++; neto++; } }
