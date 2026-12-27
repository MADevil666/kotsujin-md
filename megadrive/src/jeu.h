/* jeu.h : logique de Kotsujin, transcrite du code PC-98 (les adresses en commentaire sont celles de COTSUJIN.COM).
   Aucune dependance a SGDK : le meme code est compile pour la ROM et pour la comparaison avec l'original (oracle/compare.py). */
#ifndef JEU_H
#define JEU_H
typedef unsigned char U8; typedef signed char S8; typedef unsigned short U16; typedef signed short S16; typedef unsigned long U32; typedef signed long S32;

/* image : en-tete d'origine (l, h, 4 mots de collision, type, periode, vues-1) + numero global pour l'affichage */
typedef struct { S16 y; U16 tuile; S16 x; U8 taille,bidon; } PIECE;     /* un sprite materiel ; x et y contiennent deja les 128 du VDP ; tuile = rang dans le bloc + retournements */
typedef struct { const PIECE *p; U16 bloc4,n; } VUE;                    /* bloc4 = numero du bloc de tuiles x 4 */
typedef struct { S16 dx,dy,cw,ch; U16 l8,h; U8 type,per,nv,bidon; U16 num; S16 ax,ay; U16 bx,lx,by,ly; const VUE *vues; U16 fx,gx,fy,gy; S16 cx,cy; void (*anim)(void); void (*const *code)(void); void (*tic)(void); } IMG;   /* 58 octets, lus par affiche_a.s ; cx, cy = ax-64fx, ay-64fy ; anim : routine selon le type ; code : une routine par vue (vues_a.s) ; ax, ay : demi-taille, pour passer du centre au coin ; l8 = largeur en octets de 8 points, paire ; bx..ly : peut toucher l'ecran ; fx..gy : toutes les pieces de toutes les vues y sont entieres */

typedef struct ENN { S16 x,y; U8 ang,vue,b7,b6; S16 vx,vy; U16 defil,img; const U8 *fiche; S16 vit,vie; U16 viemax; U8 touche,op; U16 tempo;
  const U8 *script; U16 f1,f2; struct ENN *parent; U16 tir; S16 tirs; U16 id,seg; union { struct ENN *e; U32 l; } suite; U8 b1,b2; } ENN;   /* b7:b6 = mot +6 */
#define W6(p) (*(U16*)&(p)->b7)
#ifdef SUB
#define BASE16 0UL             /* deuxieme processeur (sub/) : toute sa memoire vive est sous 10000 */
#else
#define BASE16 0xFFFF0000UL    /* pointeurs gardes sur 16 bits */
#endif
#define NENN 128
typedef struct { S16 x,y; U8 ang,vue,b7,b6; S16 vx,vy; U16 f; S16 img; } TIR;       /* tirs du joueur, 16 octets */
#define NTIR 104
typedef struct { S16 x0,x1,y0,y1; TIR *t; } BTIR;                                  /* 12 octets, lus par logique_a.s */
typedef struct BAL { S16 x,y; U8 ang,vue,b7,b6; S16 vx,vy; U16 type; struct BAL *suiv; } BAL;   /* tirs ennemis */
#define NBAL 128
typedef U8 bool_t;
typedef struct ECL { S16 x,y; U8 type,vue,b7,b6; struct ECL *suiv; } ECL;            /* impacts */
#define NECL 32
typedef struct DEB { S16 x,y; U8 ang,vue,b7,b6; S16 vx,vy; U16 img; U8 vieb,frole; struct DEB *suiv; } DEB;  /* debris */
#define NDEB 48
typedef struct PUC { S16 x,y; U8 ang,vue,b7,b6; S16 vx,vy; U16 img; struct PUC *suiv; } PUC;  /* puces CO2 (bonus) */
#define NPUC 129
typedef struct ETO { S16 x,y; U16 vit,ray,rot,img,b8; struct ETO *suiv; S16 libre; U16 col,cel,rg; } ETO; /* col, cel, rg : affichage, valeurs tirees de x (affiche_a.s) ; qui change x met col a 8000 */       /* etoiles */
#define NETO 64
typedef struct { S16 x,y; U8 ang,vue,b7,b6; } SEG;
typedef struct { S16 x,y; U8 ang,vue,b7,b6; U16 vit,pas; S16 tete; U16 nseg,image; } LAS;   /* lasers a tete chercheuse, 18 octets */
typedef struct { S16 x,y; U8 ang,vue,b7,b6; U16 l8,la,lc; S16 e; U16 l10; } LAS2;            /* depart des lasers (1EBC) */
typedef struct { S16 x,y; U8 ang,vue,b7,b6; U32 score,extend; S16 roulis; U16 bombe; S16 cibley; U16 bonus,bonus2; S8 arme,sub; U8 tarme,tsub,invinc,vies,mort,delai,puces52,puces53,puces54,puces55,b56,rate,b58,tbombe,bombes,bouclier,cpt5c; S16 dep[18]; U16 t5d; U8 las_refait_,las_loin_; } JOU;   /* las_ : 84 et 85, pres du reste pour logique_a.s */
/* classement : 10 rangs en NORMAL, 10 en SCORE ATTACK ; sauvegardes par sauve() dans main.c */
typedef struct { U32 score; U8 nom[3],niv; } SCORE; extern SCORE scores[2][10],*classe; U16 classe_entre(void); void saisie_debut(void); void saisie_image(void);
extern U8 pan_voulu[36] __attribute__((aligned(4))); extern U32 record; 
#ifdef ESSAI
extern U16 texte[21*32];
#else
extern U16 *texte;   /* alloue par main : au demarrage SGDK a besoin de la memoire */
#endif
extern U8 bal_pret /* les tuiles des boulettes sont en memoire video (main.c) */,texte_n,credits,finale; bool_t bilan_suit(void); void jeu_finale(void); void jeu_passe(void); void fin_boss(void); extern U32 b_total;   /* textes du jeu : rangees 2 a 22 du plan A (le bilan : 14 a 22) ; texte_n : images ou les envoyer encore */
extern U8 txt_jeu; void ecrit(U16 bx,const char *c,U16 k); void nombre(U16 x,U16 y,U32 v,U16 k); void texte_efface(void); void jeu_fondu(void); void jeu_armes(U16 n); void jeu_reprend(void);
extern U8 pan_credit; void pan_debut(void); void panneau(void);   /* textes du panneau : caracteres voulus (bit 7 : rouge), dans l'ordre de PAN_CASES */

extern ENN enn[NENN]; extern U8 occ[NENN]; extern TIR tir[NTIR]; extern BAL bal[NBAL],*balact,*ballib; extern ECL ecl[NECL],*eclact,*ecllib;
extern DEB deb[NDEB],*debact,*deblib; extern PUC puc[NPUC],*pucact,*puclib; extern ETO eto[NETO],*etoact,*etolib;
extern SEG segs[8][32]; extern S16 hpos[8],hx[8][160],hy[8][160]; extern S16 hang[8][160]; extern U16 pangle[8][32],plist[8][32];
extern LAS las[5]; extern LAS2 las2[5]; extern SEG lseg[5][8]; extern S16 lhx[5][64],lhy[5][64]; extern U8 lha[5][64];
extern JOU jou;
BTIR *cherche_tir(BTIR *a);          /* logique_a.s */
extern U32 alea; extern U16 niveau,image,position,defilpx,vitdef,partie,nid,fondu,rang; extern S16 fondupas,fondumin,fondumax;
U16 decor_ligne(U16 r); extern U8 touche,ndem,f1707,f1708,f1709,f170a,f170b,aniv,cad30,simple,mania,message,side,pucsup,bonus45,bpl[4];
extern U16 etov,etost; extern S16 etocx,etocy; extern U8 etomode;
extern U16 pucidx; extern U8 bilan; extern U16 defacc,defpas; extern U8 defchg; extern U16 defnouv;
extern U16 apnum,apfin; extern U16 nfiches; extern const U8 *DAT,*APP; extern const IMG *pat[146]; extern const U16 *PATN[3]; extern const IMG *const IMT[47];
extern const IMG IM[]; extern const S16 TRIG[256];
extern void (*son)(U16 n), (*zik)(S16 n);   /* bruitage ; musique (-1 : fondu) */

#include "images.h"
void jeu_donnees(U16 n);             /* pose DAT, APP, PATN, nfiches, apfin */
void jeu_niveau(U16 n);              /* ABEB + ACFB : debut de niveau */
void jeu_partie(void);               /* 0C61 : nouvelle partie */
void jeu_image(void);                /* une image de logique : 0956 a 0979 */
void jeu_anime(void);                /* avance des animations et du defilement, faite par l'affichage d'origine (0EB3) */
U8 vue_anim(const IMG *im,U8 *ang);  /* 42C4 ; ang pointe sur {ang,vue,b7,b6} */
U16 hasard(void); U16 hasardn(U16 n); void vecteur(U16 a,S16 v,S16 *dx,S16 *dy); U16 angle(S16 x0,S16 y0,S16 x1,S16 y1);
#endif
