// cd.h : le deuxieme processeur du Mega-CD, utilise depuis la cartouche (« mode 1 ») quand il est la. Il joue le moteur (sub/), ce fichier et cd_image.h lui parlent.
// Sans Mega-CD (ou avec C enfonce a l'allumage) rien ne change : cd reste faux et le moteur tourne ici.
#include "partage.h"
#include "sub_adr.h"
#define P8(a) (*(vu8*)(a))
#define P16(a) (*(vu16*)(a))
#define CD_ORDRE P16(0xA12010)
#define CD_TOUCHE P16(0xA12012)
#define CD_DRAP  P16(0xA12014)
#define CD_LIBRE P16(0xA12016)            // 0 : la banque d'echange est encore en lecture ici, l'autre attend pour echanger
#define CD_FAIT  P16(0xA12020)
#define CDZ ((ZONE*)(0x600000 + P_ZONE))
extern const u8 DISTB[], BAL_POINTS[], SUB_BIN[], SUB_BIN_FIN[], SUB_DEBUT[], SUB_DEBUT_FIN[]; extern U16 vol_n; extern SPR sats[2][MAXSPR + 1];
static struct { u8 la : 1, vol : 1, fin : 1, passe : 1, suivant : 1; } cd_; static u16 cd_der;
#define cd cd_.la
#define cd_vol cd_.vol
#define cd_fin cd_.fin
#define cd_passe cd_.passe
#define suivant_passe cd_.suivant
//      // cd_vol : une image est en cours la-bas
static bool cd_attend(u16 trames_)
{
    u32 t = vtimer; while (CD_FAIT != cd_der || CD_FAIT != cd_der) if (vtimer - t > trames_) { cd = cd_vol = FALSE; return FALSE; }
    return TRUE;
}
static void cd_envoie(u16 o, u16 drap) { CD_DRAP = drap; cd_der = ((cd_der & 0xFF00) + 0x100) | o; CD_ORDRE = cd_der; }
static void cd_ordre(u16 o)                // avec l'etat d'ici ; l'appelant fait ensuite la meme chose sur sa copie
{
    if (!cd) return;
    mir_ecrit(&CDZ->m); CD_LIBRE = 1; cd_envoie(o, 0); cd_attend(120);
}
static bool cd_bus(u8 marche)              // arrete le deuxieme processeur (marche : 1, ou 0 s'il est a zero) : sa memoire se voit alors en 420000, par 128 Ko
{
    u32 t = vtimer; P8(0xA12001) = 2 | marche; while (!(P8(0xA12001) & 2)) { P8(0xA12001) = 2 | marche; if (vtimer - t > 60) return FALSE; } return TRUE;
}
static void cd_copie(u32 dst, const void *src, u32 n)
{
    const u8 *s = src;
    while (n) { u32 o = dst & 0x1FFFF, k = 0x20000 - o; if (k > 0x8000) k = 0x8000; if (k > n) k = n; P8(0xA12003) = (dst >> 17) << 6; memcpy((void*)(0x420000 + o), s, k); dst += k; s += k; n -= k; }
}
static bool cd_pareil(u32 dst, const u8 *s, u32 n)         // un mot long sur 16
{
    for (; n >= 64; n -= 64, dst += 64, s += 64) { P8(0xA12003) = (dst >> 17) << 6; if (*(vu32*)(0x420000 + (dst & 0x1FFFF)) != *(const u32*)s) return FALSE; } return TRUE;
}
static void cd_demarre(void)
{
    if (P8(0xA10001) & 0x20 || P16(0x400100) != 0x5345 || P16(0x400102) != 0x4741) return;            // rien sur la prise d'extension, ou pas de BIOS du Mega-CD
    JOY_update(); if (JOY_readJoypad(JOY_1) & BUTTON_C) return;
    P16(0xA12002) = 0xFF00; P8(0xA12001) = 3; P8(0xA12001) = 2; P8(0xA12001) = 0; waitMs(100);      // remise a zero du circuit
    if (!cd_bus(0)) return;
    P8(0xA12002) = 0; cd_copie(0, SUB_DEBUT, SUB_DEBUT_FIN - SUB_DEBUT); cd_copie(0x10000, SUB_BIN, SUB_BIN_FIN - SUB_BIN);
    if (!cd_pareil(0x10000, SUB_BIN, SUB_BIN_FIN - SUB_BIN)) return;
    for (u16 i = 0; i < 8; i++) P16(0xA12010 + i * 2) = 0;
    P8(0xA1200E) = 0; P8(0xA12001) = 0; waitMs(20); P8(0xA12001) = 1;
    u32 t = vtimer; while (P16(0xA1202C) != 0x4B4F) if (vtimer - t > 60) return;
    cd = TRUE; cd_der = 0; CD_LIBRE = 1;
    for (u16 i = 0; i < 2; i++) { memcpy((void*)(0x600000 + P_DISTB), DISTB, 0x8000); memcpy((void*)(0x608000 + P_DISTB), DISTB + 0x8000, 0x8000); memcpy((void*)(0x600000 + P_POINTS), BAL_POINTS, 57600); cd_envoie(C_ECHANGE, 0); if (!cd_attend(60)) return; }
    CDZ->r_eto = eto_tuile; CDZ->r_fum = fum_tuile; CDZ->r_bal = TILE_ATTR_FULL(PAL2, TRUE, FALSE, FALSE, T_DECOR - 1); CDZ->r_comp = TILE_ATTR_FULL(PAL2, TRUE, FALSE, FALSE, T_DECOR + BAL_N);
    cd_envoie(C_REGLE, 0); cd_attend(60);
}
static void cd_avant(void) { mir_ecrit(&CDZ->m); }                                                  // l'etat d'avant jeu_niveau, joue des deux cotes
static void cd_niveau(u16 n)               // les donnees du niveau, puis le meme debut la-bas
{
    if (!cd_bus(1)) { cd = FALSE; return; }
    cd_copie(SUB_D, DAT, 0x5C00); cd_copie(SUB_A, APP, 0x2C80); cd_copie(SUB_CARTE, NIVEAUX[niveau].carte, 65592); P8(0xA12001) = 1; while (P8(0xA12001) & 2) ;
    CDZ->r_n = n; CDZ->r_finale = n == FINALE; CDZ->r_premiere = T_SPR; CDZ->r_nombre = niveau == 6 ? N_SPR - 16 : N_SPR;
    CD_LIBRE = 1; cd_envoie(C_NIVEAU, 0); cd_attend(120);
}
static void cd_quitte(void)                // le moteur d'ici reprend (saisie du nom, conseil) : ses tables de sprites ont servi de boite aux lettres
{
    if (!cd) return;
    for (u16 i = 0; i <= MAXSPR; i++) sats[0][i].tl = sats[1][i].tl = i + 1; vol_n = 0;
}
