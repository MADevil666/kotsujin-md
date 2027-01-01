/* sub.c : le moteur du jeu (jeu.c, affiche.c, affiche_a.s, logique_a.s, vues_a.s) sur le 68000 a 12,5 MHz du Mega-CD. Aucun appel au BIOS.
   Il joue la logique, compose la table des sprites et les cases du plan A ; le principal garde l'ecran, le decor, le son et la manette. */
#include "../src/partage.h"
#define P8(a) (*(volatile U8*)(a))
#define P16(a) (*(volatile U16*)(a))
#define ORDRE_ P16(0xFFFF8010)
#define TOUCHE P16(0xFFFF8012)
#define DRAPEAUX P16(0xFFFF8014)
#define LIBRE  P16(0xFFFF8016)            /* le principal a fini de lire sa banque */
#define FAIT   P16(0xFFFF8020)
#define VIE    P16(0xFFFF802C)
#define CHRONO P16(0xFFFF800C)            /* 30,72 microsecondes, 12 bits */
#define Z ((ZONE*)(0xC0000+P_ZONE))
static U8 ret; static U16 tuiles0[21*32] __attribute__((aligned(4))),corps0[192]; static U32 comp0[2][MAXCOMP][8]; static U16 sons[NSONS],nsons,duree,tu_vu; extern U16 corps_tu; extern U16 vol_n,ray_on; extern U8 bal_pret;
/* gcc l'appelle pour copier jou : adresses paires */
void *memcpy(void *a,const void *b,unsigned long n){ U32 *d=a; const U32 *s=b; U16 k=n>>2; for(;k;k--) *d++=*s++; if(n&2){ *(U16*)d=*(const U16*)s; } return a; }
/* voyants de la console, bit 1 READY, bit 0 ACCESS ; octet seul : FF8001 a 0 remet le lecteur a zero */
U8 voy;                                   /* la valeur envoyee, pour test/cd_voyants.py */
static void voyant(U8 v){ voy=v; P8(0xFFFF8000)=v; }
static void veille(U16 t){
#ifdef ESSAI_VEILLE                       /* Genesis Plus GX endort le processeur quand il relit le meme registre sans attendre : OPT="-O2 -DESSAI_VEILLE" bash mk.sh pour essayer veille() */
  volatile U16 i; for(i=0;i<300;i++) ;
#endif
  if(voy!=3&&((CHRONO-t)&0xFFF)>2600) voyant(3); }   /* attente de plus de 80 ms (pause, CONTINUE) : ne pas rester eteint */
static void echange(void){ U16 t=CHRONO; while(!LIBRE) veille(t); ret^=1; P8(0xFFFF8003)=4|ret; while((P8(0xFFFF8003)&5)!=(4|ret)) ; }
static void note_son(U16 n){ if(nsons<NSONS) sons[nsons++]=n; }
static void note_zik(S16 n){ if(nsons<NSONS) sons[nsons++]=0x100+n; }
static void lit(void){ mir_lit(&Z->m); }
static void vide(void){ U32 *z=(U32*)texte; U16 i; for(i=21*16;i;i--) *z++=0; }
/* allumes, les voyants clignotent une seconde (54 images, 3 + 3) :
   ACCESS quand le vaisseau est touche (vie ou bouclier perdu), READY quand un boss change de forme, quand un mini-boss est detruit (phase, jeu.c) ou commence a exploser (170A bit 0 ; pas dans la sequence finale) */
extern U8 phase;
static U8 ecl_acces,ecl_pret;
static void voyants(U8 mort,U8 bouclier,U8 b170a){ U8 v=3; if((jou.mort&&!mort)||(bouclier&~jou.bouclier&1)) ecl_acces=54; if(phase||(f170a&~b170a&1&&niveau&&niveau!=6)) ecl_pret=54; phase=0;
  if(ecl_acces&&--ecl_acces%6>2) v&=~1; if(ecl_pret&&--ecl_pret%6>2) v&=~2; voyant(v); }
static void image_faite(U16 dr){ U16 t0=CHRONO,i,c,fini,passe=dr&F_PASSE,defil=defilpx; ZONE *z=Z;
  if(!(dr&F_AVANCE)){ c=cad30?duree>>1:duree; lourde=c>703?2:c>569?1:0; } else lourde=0;   /* 340 et 275 lignes de 63,56 microsecondes */
  touche=TOUCHE; bal_pret=dr&F_BAL?1:0; nsons=0; { U8 m=jou.mort,b=jou.bouclier,c170=f170a; jeu_image(); if(passe) jeu_passe(); else jeu_anime(); voyants(m,b,c170); }
  /* textes_jeu de main.c */
  fini=bilan_suit(); if(message){ if(dr&F_ETEINT){ for(i=4;i<26;i++) texte[10*32+i]=0; } else ecrit(0x790,"LET'S PLAY `abcMANIA!!",1); texte_n=0xFF; }
  z->texte_env=texte_n?niveau==6||bilan==0xFF?2:1:0; if(texte_n&&texte_n!=0xFF) texte_n--;
  if(!passe){ aff_ferme(); }
  z->fini=fini; z->defil=defil; z->perdus=aff_perdus; z->manques=aff_manques; z->allege=eto_masque; z->vol_n=vol_n;
  z->nsons=nsons; for(i=0;i<nsons;i++) z->sons[i]=sons[i];
  if(!passe){ const U32 *s; U32 *d;
    z->tampon=bal_page; z->page=etopage; z->neto=neto; z->nspr=nspr; z->nenv=nenv; z->bal_nc=bal_nc; z->corps=corps_pl?corps_coul&0x2000?2:1:0; z->corps_pos=corps_pos;
    s=(const U32*)envois; d=(U32*)z->env; for(i=nenv;i;i--){ *d++=*s++; *d++=*s++; }
    s=(const U32*)sat; d=(U32*)z->sat; for(i=nspr?nspr:1;i;i--){ *d++=*s++; *d++=*s++; }
    s=(const U32*)etoc[etopage]; d=(U32*)z->etoc; for(i=neto;i;i--) *d++=*s++;
    s=bal_t[bal_page]; d=z->bal[0]; for(i=bal_nc<<3;i;i--) *d++=*s++;
    if((z->corps_neuf=z->corps&&corps_tu!=tu_vu)){ tu_vu=corps_tu; s=(const U32*)corps_t; d=(U32*)z->corps_t; for(i=96;i;i--) *d++=*s++; } }
  if(z->texte_env){ const U32 *s=(const U32*)texte; U32 *d=(U32*)z->texte; for(i=21*16;i;i--) *d++=*s++; }
  mir_ecrit(&z->m); z->duree=duree=(CHRONO-t0)&0xFFF; }
void principal(void){ U16 o,vu=0,dr;
  P8(0xFFFF8003)=4; while((P8(0xFFFF8003)&5)!=4) ; ret=0; texte=tuiles0; corps_t=corps0; bal_t[0]=comp0[0][0]; bal_t[1]=comp0[1][0]; son=note_son; zik=note_zik;
  exp_on=ray_on=exp_court=vol_on=ecl_court=corps_on=1; FAIT=0;
  ecl_acces=ecl_pret=0; voyant(3);
  VIE=0x4B4F;
  for(;;){
    { U16 t=CHRONO; do { o=ORDRE_; veille(t); } while(o==vu||o!=ORDRE_); }
    vu=o; dr=DRAPEAUX;
    switch(o&255){
      case C_ECHANGE: echange(); break;
      case C_REGLE: echange(); eto_tuile=Z->r_eto; fum_tuile=Z->r_fum; bal_tuile=Z->r_bal; bal_comp=Z->r_comp; break;
      case C_PARTIE: echange(); lit(); jeu_partie(); break;
      case C_NIVEAU: echange(); lit(); vide(); if(Z->r_finale) jeu_finale(); else jeu_niveau(Z->r_n); aff_init(Z->r_premiere,Z->r_nombre); pan_debut(); panneau(); vide(); duree=0; tu_vu=0; break;
      case C_REPREND: echange(); lit(); jeu_reprend(); break;
      case C_FIN_BOSS: echange(); lit(); fin_boss(); break;
      case C_IMAGE: if(dr&F_ENTREE){ echange(); lit(); if(!texte_n) vide(); } image_faite(dr); echange(); break;
    }
    FAIT=o; } }
