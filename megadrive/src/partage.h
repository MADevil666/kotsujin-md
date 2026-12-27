/* partage.h : ce que les deux processeurs s'echangent quand un Mega-CD est la (cd.h sur le principal, sub/sub.c sur l'autre). Memoire d'echange en mode 1M :
   deux banques de 128 Ko, une chacun, echangees par le deuxieme processeur. Dans les deux banques : table des distances, points des boulettes, puis la zone ci-dessous. */
#ifndef PARTAGE_H
#define PARTAGE_H
#include "jeu.h"
#include "affiche.h"
enum { C_RIEN, C_PING, C_ECHANGE, C_REGLE, C_PARTIE, C_NIVEAU, C_REPREND, C_FIN_BOSS, C_IMAGE };
#define F_ENTREE 1     /* image : etat a relire d'abord */
#define F_PASSE  2     /* FRAME RATE 30 : image de logique non dessinee */
#define F_ETEINT 4     /* clignotement du texte */
#define F_BAL    16    /* les tuiles des boulettes sont en memoire video */
#define F_AVANCE 8     /* une image d'avance attend : aucun allegement */
#define P_DISTB  0x00000
#define P_POINTS 0x10000
#define P_ZONE   0x1E100
/* variables du moteur que main.c lit ou change ; meme liste des deux cotes */
extern U16 lig[50],lig_r,lig_n,lig_suiv; extern U8 side,txt_jeu,lourde;
#define MIROIR \
  M(JOU,jou) M(U32,alea) M(U32,b_total) M(U32,record) M(U16,niveau) M(U16,image) M(U16,position) M(U16,defilpx) M(U16,vitdef) M(U16,partie) M(U16,fondu) M(U16,rang) \
  M(S16,fondupas) M(S16,fondumin) M(S16,fondumax) M(U16,etov) M(U16,etost) M(S16,etocx) M(S16,etocy) M(U16,defacc) M(U16,defpas) M(U16,defnouv) M(U16,lig_r) M(U16,lig_n) M(U16,lig_suiv) \
  M(U8,f1707) M(U8,f1708) M(U8,f1709) M(U8,f170a) M(U8,f170b) M(U8,aniv) M(U8,cad30) M(U8,simple) M(U8,mania) M(U8,message) M(U8,bilan) M(U8,etomode) M(U8,defchg) M(U8,texte_n) M(U8,txt_jeu) \
  M(U8,credits) M(U8,finale) M(U8,pan_credit) M(U8,side) M(U8,pan_voulu[36]) M(U16,lig[50])
typedef struct {
#define M(t,n) t n;
  MIROIR
#undef M
} MIR;
#define CHAMPS E(jou) E(alea) E(b_total) E(record) E(niveau) E(image) E(position) E(defilpx) E(vitdef) E(partie) E(fondu) E(rang) E(fondupas) E(fondumin) E(fondumax) E(etov) E(etost) E(etocx) E(etocy) \
  E(defacc) E(defpas) E(defnouv) E(lig_r) E(lig_n) E(lig_suiv) E(f1707) E(f1708) E(f1709) E(f170a) E(f170b) E(aniv) E(cad30) E(simple) E(mania) E(message) E(bilan) E(etomode) E(defchg) \
  E(texte_n) E(txt_jeu) E(credits) E(finale) E(pan_credit) E(side)
#define COPIE4(d,s,n) { U32 *d_=(U32*)(d); const U32 *s_=(const U32*)(s); U16 n_=(n); for(;n_;n_--) *d_++=*s_++; }
static inline void mir_lit(const MIR *q){
#define E(n) n=q->n;
  CHAMPS
#undef E
  COPIE4(pan_voulu,q->pan_voulu,9) COPIE4(lig,q->lig,25) }
static inline void mir_ecrit(MIR *q){
#define E(n) q->n=n;
  CHAMPS
#undef E
  COPIE4(q->pan_voulu,pan_voulu,9) COPIE4(q->lig,lig,25) }
#define NSONS 24
typedef struct {
  MIR m;
  /* du principal vers l'autre (C_REGLE, C_NIVEAU) */
  U16 r_eto,r_fum,r_bal,r_comp,r_premiere,r_nombre,r_n,r_finale;
  /* resultats d'une image */
  U16 fini,defil,texte_env,tampon,page,neto,nspr,nenv,bal_nc,corps,corps_pos,corps_neuf,vol_n,perdus,manques,duree,allege,nsons;
  S16 sons[NSONS];                       /* bruitage n ; musique : 0x100 + n */
  ENVOI env[MAXENV]; SPR sat[MAXSPR]; U16 corps_t[192]; CASE etoc[MAXETO]; U32 bal[MAXCOMP][8]; U16 texte[21*32];
} ZONE;
_Static_assert(sizeof(ZONE)<=0x20000-P_ZONE,"zone d'echange trop grande");
#endif
