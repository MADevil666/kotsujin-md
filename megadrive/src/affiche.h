/* affiche.h : moteur de sprites. Sans SGDK : remplit sat[] et la liste d'envois, que main.c transmet au VDP pendant le retour de trame. */
#ifndef AFFICHE_H
#define AFFICHE_H
#include "sprites.h"
typedef struct { S16 y; U16 tl; U16 attr; S16 x; } SPR;           /* format du VDP */
typedef struct { const U8 *src; U16 dst,mots; } ENVOI;            /* dst = adresse VRAM */
#define MAXSPR 80
#define MAXENV 24
extern SPR *sat,*satfin,*satp;   /* deux tables : l'une attend le retour de trame pendant que l'autre se remplit */
extern U16 nspr; extern ENVOI envois[MAXENV]; extern U16 nenv,tuiles_env;
extern U16 aff_perdus,aff_manques,aff_evince;                       /* mesures : pieces hors table, vues sans place ou reportees */
extern U16 aff_budget;                                              /* tuiles envoyees au plus par image */
void aff_debut(void); void aff_init(U16 premiere,U16 nombre);
void anime_segs(const IMG *m,void *g,U32 n); void anime_balles(void *b,const IMG *const *t); void *anime_debris(void *d,const IMG *const *t,void *fin); void anime_tirs(void); void anime_fumees(void); typedef struct { S16 x,y; U16 base,rang; } FUMP; extern FUMP fum_place[30]; extern U8 lourde;   /* fumees : place calculee une fois, elles ne bougent pas */ extern U16 deb_masque,bout_masque,ecl_masque,gros_masque,eto_masque,fum_masque; void anime_ennemis(U32 haut,U32 bas); void anime_etoiles(void);   /* affiche_a.s */
void aff_ferme(void);                                               /* compte les sprites et termine la chaine */
#ifdef REFC
void objet_c(const IMG *m,void *p,U16 attr);
#define objet objet_c
#else
/* anime l'objet (p : x, y, angle, vue, sens, compteur) et pose sa vue : affiche_a.s */
static inline void objet(const IMG *m,void *p,U16 attr){ register const IMG *a __asm__("a0")=m; register void *b __asm__("a1")=p; register U16 c __asm__("d0")=attr;
  __asm__ volatile("jsr objet_a":"+a"(a),"+a"(b),"+d"(c)::"d1","d2","d3","d4","d5","d6","a2","a3","a4","cc","memory"); }
#endif
void aff_etoile(U32 k,S32 x,S32 y);                                 /* etoiles : points poses sur le plan A, sans sprite */
#define PLAN_A 0xC000                                               /* plans de 32x32 cases ; l'ordre VDP d'une case vaut 0x4000+rang*2 : 0x0003 */
#define MAXCASB 120  /* cases de boulettes par image ; meme valeur dans affiche_a.s */
#define MAXETO (144+MAXCASB)   /* cases du plan A par image : etoiles, puis fumees (134 au plus vu, oracle/cases.py) ; meme valeur dans affiche_a.s ; la RAM est presque pleine */
typedef struct { U16 hi,tuile; } CASE;                            /* mot haut de l'ordre VDP (le bas est toujours 3), case */
extern CASE etoc[3][MAXETO],*etocp; extern U16 netoc[3],etopage,neto,eto_tuile,fum_tuile;   /* trois pages : affichee (a effacer), prete, en cours */
/* boulettes rondes en cases du plan A pendant les boss (anime_balles) : bal_plan permet, bal_tuile = case de base des BAL_N tuiles fixes, bal_comp = celle des
   tuiles composees (deux boulettes ou plus dans une case), faites dans bal_t[page] : bal_nc tuiles a envoyer. Elles sont en tete de la page, affichees en dernier. */
#define MAXCOMP 48
/* grosses explosions (images 86 a 88) en cases du plan A, hors boss : exp_ok permet (main.c met exp_on), exp_l[0..exp_n[ sont au plan, la suite jusqu'a exp_c est candidate */
#define MAXEXP 8     /* comme dans affiche_a.s */
extern U16 corps_on,corps_coul,corps_pos,*corps_t; extern struct ENN *corps_pl; extern SPR *corps_s;   /* corps du boss au plan A : main.c met corps_on et corps_t (carte de 16x12 cases ; touche : le bit de palette en plus, a l'envoi) */
extern U16 vol_on,vol_n,bal_max,ecl_court;   /* volets au plan A */
#define BALPLAN 120   /* cases de boulettes posees au plus : au-dela le retour d'ecran deborde et le haut de l'image s'allume en retard (test/envoi.sh) ; le reste en sprites */
#define MAXBAL 208   /* comme dans affiche_a.s */
extern U16 exp_court,exp_dn,exp_hn,exp_dv; extern U8 exp_h[16],exp_d[24];   /* explosions abregees (exp_tri, jeu.c) */
extern U16 ray_on,exp_on,exp_ok,exp_tout,exp_n,exp_c; U16 loge(U32 b); extern struct BLV { U16 tuile,vu; } bl[]; extern U16 temps;
extern CASE *eto_fin;   /* derniere case ou une etoile (deux cases) peut commencer */
extern U8 bal_plan; extern U16 bal_page,bal_tuile,bal_comp,bal_nc; extern U32 *bal_t[2];
extern const U16 *decor_carte;   /* carte du niveau : 32768 mots, 28 par rangee, la rangee 0 en bas ; bit 12 : cache les etoiles ; l'original reprend au debut apres 65536 octets */
#ifdef ESSAI
typedef struct { S16 x,y; U16 num,v; } JRN; extern JRN journal[400]; extern U16 njrn; void note(const IMG *m,const void *p); void note_etoile(U32 k,S32 x,S32 y);
#endif
#endif
