// Kotsujin Megadrive. Titre et reglages (43D6, 4485), demos du PC-98 (touches enregistrees), partie, pause, CONTINUE ?, GAME OVER.
// Croix, A ou C = tir, B = bombe (a inverser dans CONFIG), START = pause.
#include <genesis.h>
#include "affiche.h"
#include "donnees.h"
#include "boulettes.h"
#include "film.h"
#include "places.h"
#define T_NOIR  1
#define T_PANN  (T_NOIR + 1)
#define T_ETO   (0xC800 / 32)
#define T_DECOR (T_PANN + PANNEAU_N)
#define N_DECOR 440                       // 420 motifs au plus visibles a la fois, tous niveaux
#define N_BAL   (BAL_N + MAXCOMP)         // boulettes en cases du plan A : au debut des places du decor, liberees quand il tourne en boucle (54 motifs au plus) avant les boss
#define T_SPR   (T_DECOR + N_DECOR)
#define T_FUM   (1536 - FUMEE_N)          // fumee des missiles, en cases du plan A
#define N_SPR   (T_FUM - T_SPR)            // jusqu'en C000 ; ensuite plan A C000, etoiles C800, plan B E000, defilement E800, sprites EC00, fenetre F000
#define HAUT    12                        // lignes noires au-dessus de l'image, autant en dessous
#define RANGS   27                        // rangees tenues pretes (25 visibles + 1 entamee + 1)
volatile struct { u16 images, position, score, alea_h, alea_l, trames, mode, perdus, manques, logique, affiche, nspr, duree, libre, decor, envoi, essai, graine_h, graine_l, limite, niveau, bilan, saut, son, direct, allege; } etat;   // lu par les essais
vu16 trames;

// ---- images pretes : la logique a une image d'avance sur l'ecran. Une image finie attend ici ; l'interruption de retour de trame l'envoie
// d'un bloc (tuiles, table des sprites, etoiles, defilement). Rien d'autre ne touche au VDP pendant le jeu : pas de file DMA de SGDK.
#define PAN_MAX 5                         // cases de texte redessinees au plus par image
#define MAXDMA 96                         // une rangee de decor (29) au moins, 24 vues de sprites (coupees en deux au plus), la table
typedef struct { u32 longueur, source; u16 sourceh; u32 ordre; } ORDRE;   // mots a ecrire tels quels dans le port de commande
typedef struct { u16 cram[64], texte, nordre, neto, page, defil, images, position, score, logique, affiche, nspr, perdus, manques, decor; u32 alea; u16 corps, corps_pos; const u16 *film; ORDRE o[MAXDMA]; } IMAGE;   // film : cases du plan A a changer (ouverture)
static IMAGE *im, *enc;                   // alloues dans main : au demarrage SGDK prend 8 Ko, rendus ensuite
static vu16 prets; static u16 tete_vue, eto_page, eto_n;
static void montre(const IMAGE *q);
static void envoi(const void *src, u16 dst, u16 mots)
{
    u32 a = (u32)src; u16 reste = (u16)(0x10000 - ((a >> 1) & 0xFFFF));                         // le DMA ne franchit pas 128 Ko
    if ((a >> 1 & 0xFFFF) && reste < mots) { envoi(src, dst, reste); envoi((const u8*)src + (reste << 1), dst + (reste << 1), mots - reste); return; }
    ORDRE *o = &enc->o[enc->nordre++]; a >>= 1;
    o->longueur = 0x94009300 | ((u32)(mots >> 8) << 16) | (mots & 0xFF);
    o->source = 0x96009500 | ((a & 0xFF00) << 8) | (a & 0xFF); o->sourceh = 0x9700 | ((a >> 16) & 0x7F);
    o->ordre = 0x40000080 | ((u32)(dst & 0x3FFF) << 16) | (dst >> 14);
}

// ---- fondus (FB96) : 0 noir, 1000 couleurs du jeu, 4000 blanc. Les 64 couleurs repartent quand une des 8 intensites change
static u16 pal[64], fondu_vu; static u8 fond_t[8]; static u8 francs;     // francs 2 : CONFIG, le titre assombri, sauf les couleurs 27, 30 et 31 des lettres ; 1 : les couleurs 17 a 19 (textes du classement) echappent au fondu, comme le texte du PC-98
static void fondu_suit(void)
{
    if (fondu == fondu_vu) return;
    u8 t[8]; bool b = FALSE; fondu_vu = fondu;
    for (u16 c = 0; c < 8; c++)
    {
        u16 v = fondu <= 1000 ? divu(mulu(c, fondu) + 500, 1000) : c + divu(mulu(7 - c, fondu - 1000) + 1500, 3000); if (v > 7) v = 7;
        t[c] = v << 1; if (t[c] != fond_t[c]) { fond_t[c] = t[c]; b = TRUE; }
    }
    if (!b) return;
    const u16 *s = pal; u16 *d = enc->cram;
    for (u16 i = 64; i; i--) { u16 v = *s++; *d++ = t[v >> 9 & 7] << 8 | t[v >> 5 & 7] << 4 | t[v >> 1 & 7]; }
    if (francs == 1) for (u16 i = 17; i < 20; i++) enc->cram[i] = pal[i];
    if (francs == 2) { enc->cram[27] = 0xEEE; enc->cram[30] = 0xEE0; enc->cram[31] = 0xE00; }
    enc->cram[0] = 0;                                                                           // couleur de fond : la bande du bas reste noire
    ORDRE *o = &enc->o[enc->nordre]; envoi(enc->cram, 0, 64); o->ordre = 0xC0000080;
}

// ---- decor : les motifs entrent en memoire video quand leur rangee arrive et rendent leur place quand elle sort
static u16 place[1024], usage[N_DECOR];   // place 0 : absent ; usage par place, sur 16 bits (la case vide revient plus de 256 fois)
static u16 libre_t[N_DECOR];              // places libres : par le bas ; pendant qu'on degage celles des boulettes, les places a degager sont par le haut (nbas) et ne servent qu'en dernier
static u16 nlibre, nbas, tenues, seuil, bal_env, bas, haut;   // seuil : premiere place du decor ; tenues : places encore a degager ; bal_env : tuiles deja envoyees
 static const NIVEAU *niv;
static u16 (*cases)[32];
static u8 gele; static u16 ligne_de[32];                   // rangee de la carte tenue par chaque rangee du plan B
static inline const u16 *carte_rangee(u16 r) { return niv->carte + (u16)((ligne_de[r & 31] * 28) & 0x7FFF); }
static void entre(u16 r)
{
    ligne_de[r & 31] = decor_ligne(r); const u16 *c = carte_rangee(r); u16 *d = cases[r & 31]; const u8 *tuiles = niv->tuiles;      // la carte se prolonge d'une rangee : pas de bouclage au milieu
    for (u16 i = 0; i < 28; i++)
    {
        u16 m = *c++, t = m & 1023, p = place[t];
        if (p < seuil)                                                                           // absent, ou a deplacer (les rangees d'avant gardent l'ancienne place)
        {
            if (nlibre) p = libre_t[--nlibre];
            else if (p) goto la;
            else if (nbas) { p = libre_t[N_DECOR - nbas--]; tenues++; }
            else { d[i] = 0; continue; }
            place[t] = p;                                                    // envoi() d'une tuile, sans test : DECORS est aligne sur 32 octets
            u32 a = (u32)(tuiles + (t << 5)) >> 1; u16 v = p << 5; ORDRE *o = &enc->o[enc->nordre++];
            o->longueur = 0x94009310; o->source = 0x96009500 | ((a & 0xFF00) << 8) | (u8)a; o->sourceh = 0x9700 | ((u16)(a >> 16) & 0x7F); o->ordre = 0x40000080 | ((u32)(v & 0x3FFF) << 16) | (v >> 14);
        }
    la: usage[p - T_DECOR]++; d[i] = p | (m & 0x2000);
    }
    envoi(d, 0xE000 + (((24 - r) & 31) << 6), 28);
}
static void sort(u16 r)
{
    const u16 *c = carte_rangee(r), *d = cases[r & 31];
    for (u16 i = 0; i < 28; i++)
    {
        u16 t = *c++ & 1023, p = *d++ & 0x7FF;
        if (p && !--usage[p - T_DECOR]) { if (p >= seuil) libre_t[nlibre++] = p; else { tenues--; if (!bal_env) libre_t[N_DECOR - ++nbas] = p; } if (place[t] == p) place[t] = 0; }
    }
}
static void decor_debut(u16 n)
{
    niv = &NIVEAUX[n]; decor_carte = niv->carte; memset(place, 0, sizeof place); memset(usage, 0, sizeof usage); nlibre = N_DECOR; nbas = tenues = 0; seuil = 1; bal_env = 0; bal_pret = 0;
    for (u16 i = 0; i < N_DECOR; i++) libre_t[i] = T_DECOR + i;
    gele = f1709; bas = haut = 0; while (haut < RANGS) { enc->nordre = 0; entre(haut++); SYS_disableInts(); enc->corps = 0; montre(enc); SYS_enableInts(); } enc->nordre = 0;
    memcpy(pal, niv->pal, 64); memcpy(pal + 32, SPR_PAL, 32); memcpy(pal + 48, PAL_TOUCHE, 32);
}
// la carte s'arrete, ou le decor a peu de motifs (gen/places.py) : les N_BAL premieres places du decor se vident au fil des rangees, puis recoivent les tuiles des boulettes, un peu par image
static void degage(void)
{
    u16 n = nlibre; nlibre = 0; seuil = T_DECOR + N_BAL; tenues = 0;
    for (u16 i = 0; i < N_BAL; i++) if (usage[i]) tenues++;
    for (u16 i = 0; i < n; i++) if (libre_t[i] >= seuil) libre_t[nlibre++] = libre_t[i];
    nbas = N_BAL - tenues; for (u16 i = 0, k = N_DECOR - nbas; i < N_BAL; i++) if (!usage[i]) libre_t[k++] = T_DECOR + i;
}
static void boulettes_suit(void)
{
    const u16 *q = BAL_RANGEES[niveau]; u16 l = ligne_de[bas & 31]; while (l >= q[1] && q[0] != 0xFFFF) q += 2;
    if (!f1709 && (q[0] == 0xFFFF || l < q[0]))                                                 // un decor charge arrive : les places reviennent, une image apres la derniere page a boulettes
    {
        if (seuil == 1) return;
        if (bal_pret) { bal_pret = 0; return; }
        seuil = 1; nlibre = nbas = tenues = bal_env = 0; for (u16 i = 0; i < N_DECOR; i++) if (!usage[i]) libre_t[nlibre++] = T_DECOR + i;
        return;
    }
    if (bal_pret || !bal_t[1]) return;                                                          // sans ce tampon, une image sur deux montrait des cases composees fausses (ROM de 14 h 34 a 15 h 55)
    if (seuil == 1) { degage(); return; }                                                      // des l'arret de la carte, meme si une rangee est attendue
    if (tenues)                                                                                // une rangee par image change de places, sans attendre qu'elle sorte (niveau 3 : le decor s'arrete)
    {
        static u16 tour; if (enc->nordre > MAXDMA - 29 - 38 || !nlibre) return;
        if (++tour >= (u16)(haut - bas)) tour = 0;
        sort(bas + tour); entre(bas + tour); return;
    }
    if (bal_env == BAL_N) { bal_tuile = TILE_ATTR_FULL(PAL2, TRUE, FALSE, FALSE, T_DECOR - 1); bal_comp = TILE_ATTR_FULL(PAL2, TRUE, FALSE, FALSE, T_DECOR + BAL_N); bal_pret = 1; return; }
    if (enc->nordre > MAXDMA - 40) return;
    u16 k = min(BAL_N - bal_env, 24); nbas = 0; envoi(BAL_TUILES + (bal_env << 5), (T_DECOR + bal_env) << 5, k << 4); bal_env += k;
}
static void decor_suit(void)
{
    u16 r = bas + (((enc->defil >> 3) - bas) & 0x1FFF);                                         // le defilement montre par cette image : une rangee encore entamee garde ses motifs ; il deborde a 65536
    if (bas != r)                                                                               // une rangee sort a une image, l'autre entre a la suivante : la rangee d'avance le permet
    {
        sort(bas++); if (bas == r && haut == (u16)(r + RANGS - 1)) return;
        while (bas != r) sort(bas++);
    }
    if (gele != f1709 && haut == (u16)(r + RANGS) && enc->nordre <= MAXDMA - 29 - 38)             // la carte s'arrete (1709) : la rangee chargee d'avance n'est plus la bonne
    {
        gele = f1709; if (ligne_de[(haut - 1) & 31] != decor_ligne(haut - 1)) { sort(--haut); entre(haut++); }
    }
    while (haut != (u16)(r + RANGS) && enc->nordre <= MAXDMA - 29 - 38) entre(haut++);   // le reste attend l'image suivante (deux rangees d'avance)
}

static ORDRE o_texte[9];                   // textes : les trois lignes de l'ouverture en dernier (texte = 0x10 + un bit par ligne) ; rangees 14 a 22 (bilan), 2 a 22 (fin, titre), 5 a 16 (questions) ; saisie du nom : la phrase, le rang, le nom, sans toucher aux etoiles autour
static u16 corps_vu, corps_place; static bool corps_refait;
static void corps_rect(u16 place, const u16 *t, u32 pal)      // 16x12 cases, rien au-dela de la colonne 27 ; la rangee -1 est la rangee 31, jamais affichee
{
    vu32 *d = (vu32*)VDP_DATA_PORT; u16 x = place & 63, n = x > 24 ? (56 - x) >> 2 : 8;
    for (u16 k = 12; k; k--)
    {
        const u32 *s = (const u32*)t; *(vu16*)VDP_CTRL_PORT = place; *(vu16*)VDP_CTRL_PORT = 3;
        if (s) { for (u16 i = n; i; i--) *d = *s++ | pal; t += 16; } else for (u16 i = n; i; i--) *d = 0;
        place = 0x4000 | ((place + 64) & 0x7FF);
    }
}
static void montre(const IMAGE *q)
{
    vu32 *c32 = (vu32*)VDP_CTRL_PORT; vu16 *c16 = (vu16*)VDP_CTRL_PORT, *d16 = (vu16*)VDP_DATA_PORT; const ORDRE *o = q->o; const CASE *e; u16 i;
    *c16 = 0x8F02;                                                                              // pas de 2
    for (i = q->nordre; i; i--, o++) { *c32 = o->longueur; *c32 = o->source; *c16 = o->sourceh; *c32 = o->ordre; }
#define EFFACE(k) { *c16 = e[k].hi; *c16 = trois; *d16 = zero; }
#define POSE(k) { *c16 = e[-1 - k].hi; *c16 = trois; *d16 = e[-1 - k].tuile; }
    register u16 zero = 0, trois = 3;
    for (e = etoc[eto_page], i = eto_n; i >= 8; i -= 8, e += 8) { EFFACE(0) EFFACE(1) EFFACE(2) EFFACE(3) EFFACE(4) EFFACE(5) EFFACE(6) EFFACE(7) }
    for (; i; i--, e++) EFFACE(0)
    if (q->corps != corps_vu || (corps_vu && (corps_refait || q->corps_pos != corps_place)))      // corps du boss au plan A : entre l'effacement des etoiles et les nouvelles
    {
        if (corps_vu && (!q->corps || q->corps_pos != corps_place)) corps_rect(corps_place, NULL, 0);
        if (q->corps) corps_rect(q->corps_pos, corps_t, q->corps == 2 ? 0x20002000 : 0);      // touche : PAL3 au lieu de PAL2 (la case vide reste la tuile 0)
        corps_vu = q->corps; corps_place = q->corps_pos; corps_refait = FALSE;
    }
    if (q->texte & 0x28) { *c32 = 0x46040003; for (i = 0; i < PORTAGE_N; i++) *d16 = 0; }           // ouverture, auteur du portage (rangee 24, colonnes 2 a 25) : vide avant les etoiles, ecrit apres
    if (q->texte) corps_refait = TRUE;                                                           // le texte ecrit par-dessus
    for (e = etoc[q->page] + q->neto, i = q->neto; i >= 8; i -= 8, e -= 8) {     // de la derniere a la premiere : les boulettes, en tete, passent apres les etoiles
        POSE(0) POSE(1) POSE(2) POSE(3) POSE(4) POSE(5) POSE(6) POSE(7) }
    for (; i; i--, e--) POSE(0)
    eto_page = q->page; eto_n = q->neto;
    if (q->texte & 0x10) { for (o = &o_texte[6], i = 1; i < 8; i <<= 1, o++) if (q->texte & i) { *c32 = o->longueur; *c32 = o->source; *c16 = o->sourceh; *c32 = o->ordre; }
        if (q->texte & 8) { *c32 = 0x46040003; for (i = 0; i < PORTAGE_N; i++) *d16 = PORTAGE[i]; } }
    else if (q->texte) { o = &o_texte[q->texte - 1]; *c32 = o->longueur; *c32 = o->source; *c16 = o->sourceh; *c32 = o->ordre;     // apres les etoiles, qui partagent le plan A
        if (q->texte == 4) for (i = 2, o++; i; i--, o++) { *c32 = o->longueur; *c32 = o->source; *c16 = o->sourceh; *c32 = o->ordre; } }
    if (q->film) { const u16 *f = q->film; u16 trois_ = 3; for (i = *f++; i; i--) { *c16 = *f++; *c16 = trois_; *d16 = *f++; } }     // ouverture : apres les etoiles et les textes
    *c32 = 0x40020010; *d16 = -(s16)(q->defil & 255) - HAUT;                                           // defilement vertical du plan B
}
// ---- textes du panneau : seules les cases qui changent sont recomposees (fond du cadre + caractere), dans deux jeux de tampons comme les images
static u32 pan_t[2][PAN_MAX][16]; static u8 pan_fait[PAN_N] __attribute__((aligned(4)));
// CREDIT clignote (attribut du texte PC-98 : 45 balayages allume, 15 eteint) : seules les cases de la fenetre changent
static u8 clign, pan_k;                   // pan_k : habillage du panneau en memoire video
#define HABI (PANNEAU + pan_k)
#define HAB_TITRE (side ? side + 2 : 0)
static bool eteint(void) { return (vtimer & 63) >= 48; }
static void credit_suit(void)
{
    u8 v = eteint(); if (v == clign || francs || etat.mode == 7 || enc->nordre > MAXDMA - 12) return;
    clign = v; for (u16 y = 24; y < 26; y++) envoi(HABI->carte[v] + y * 12 + 2, 0xF080 + (y << 7) + 60, 8);
}
static bool pan_suit(void)
{
    credit_suit(); u32 (*t)[16] = pan_t[enc != im]; u16 n = 0;
    for (u16 i = 0; i < PAN_N; i++)
    {
        if (!(i & 3)) { const u32 *a = (const u32*)(pan_voulu + i), *b = (const u32*)(pan_fait + i); while (*a++ == *b++) if ((i += 4) == PAN_N) return FALSE; }
        u8 v = pan_voulu[i]; if (v == pan_fait[i]) continue;
        if (n == PAN_MAX) return TRUE;                                                          // la suite a l'image suivante
        const PTEXTE *q = &PAN_CASES[i]; const u32 *f = HABI->fonds[i], *g = PAN_POLICE[(v & 127) - 32]; u32 *d = t[n++], c = v & 128 ? PAN_ROUGE : q->haut;     // le caractere est sur les lignes 4 a 11 des deux tuiles
        for (u16 k = 0; k < 4; k++) *d++ = *f++;
        for (u16 k = 0; k < 4; k++) { u32 m = *g++; *d++ = (*f++ & ~m) | (c & m); }
        if (!(v & 128)) c = q->bas;
        for (u16 k = 0; k < 4; k++) { u32 m = *g++; *d++ = (*f++ & ~m) | (c & m); }
        for (u16 k = 0; k < 4; k++) *d++ = *f++;
        d -= 16; if (i >= 29 && i <= 32)   // deux textes l'un sous l'autre (29 et 32, 30 et 31) : la tuile du milieu porte aussi un bout de l'autre
        {
            u16 a = 61 - i; g = PAN_POLICE[(pan_voulu[a] & 127) - 32]; u32 *e = i < 31 ? d + 12 : d; c = i < 31 ? PAN_CASES[a].haut : PAN_CASES[a].bas; if (i > 30) g += 4;
            for (u16 k = 0; k < 4; k++, e++) { u32 m = *g++; *e = (*e & ~m) | (c & m); }
        }
        pan_fait[i] = v; envoi(d, q->dst, 32);
    }
    return FALSE;
}
static void pan_carte(void)                // le cadre du panneau dans la fenetre
{
    const u16 *c = HABI->carte[0]; clign = 0;
    for (u16 y = 0; y < 26; y++) for (u16 x = 0; x < 12; x++) VDP_setTileMapXY(WINDOW, *c++, 28 + x, y + 1);
}
static void pan_charge(u16 k)              // SIDE ; ecran eteint
{
    pan_k = k; const u32 (*t)[8] = HABI->tuiles; VDP_loadTileData(t[0], T_PANN + PANNEAU_N - HAB_CADRE, HAB_CADRE, CPU); for (u16 i = 0; i < 7; i++) VDP_loadTileData(t[HAB_CADRE + i], HAB_DST[i], 1, CPU);
    pan_carte();
}
static void pan_ouvre(void)
{
    bool b; pan_debut(); panneau(); memset(pan_fait, 0, sizeof pan_fait);
    do { enc->nordre = 0; b = pan_suit(); SYS_disableInts(); enc->corps = 0; montre(enc); SYS_enableInts(); } while (b);
    enc->nordre = 0;
}
// Rythme de l'original : 56,42 images par seconde (mesure : emulation/cadence.py), une par balayage du PC-98, comme dans MDT5. L'avance s'accumule ;
// une image entiere d'avance = un balayage sans rien montrer (environ un sur 17). Une image en retard se paie d'abord sur cette avance.
#define AVANCE 3827                       // 65536 x (1 - 56,424 / 59,923)
// l'image occupe les lignes 12 a 211. En haut et en bas, ecran eteint, donc noir meme pendant les fondus au blanc, et un peu de marge pour l'envoi suivant.
// Allume a la fin de la ligne 11, dans le retour de ligne : allumee pendant la ligne 11, elle se voyait a partir d'un point qui changeait a chaque image (barre clignotante). Le compteur ne se recharge qu'a l'interruption
// Ligne 11 allumee mais couverte par la fenetre (noire, prioritaire, une rangee de plus jusqu'a la ligne 12) : la puce prepare les sprites d'une ligne pendant la precedente ; allumee a la ligne 12, elle y montrait ceux de la ligne 212 de l'image d'avant.
// suivante : il en faut trois, lignes 10, 21 et 211 ; la ligne en cours dit laquelle, meme si l'une a manque.
static vu8 ecran; static u16 r1_non, r1_oui;
HINTERRUPT_CALLBACK bas_ecran(void)
{
    if (GET_VCOUNTER < 100) { while (GET_VCOUNTER < 11) ; *(vu16*)VDP_CTRL_PORT = r1_oui; while (GET_VCOUNTER < 12) ; *(vu16*)VDP_CTRL_PORT = 0x9201; *(vu16*)VDP_CTRL_PORT = 0x8A00 | 189; }
    else { while (GET_VCOUNTER < 212) ; *(vu16*)VDP_CTRL_PORT = r1_non;   /* attend la fin de la ligne 211, moins d'une ligne */
           *(vu16*)VDP_CTRL_PORT = 0x9202; *(vu16*)VDP_CTRL_PORT = 0x8A00 | 10; }
}
// toujours entre deux images : change au milieu d'une image, la moitie d'un ecran restait sous l'autre (BEST 10 : le bas seul pendant une image)
static void bord(void) { u32 t = vtimer; while (vtimer == t) ; }
static void ecran_non(void) { bord(); ecran = 0; VDP_setHInterrupt(FALSE); VDP_setEnable(FALSE); }
static void ecran_oui(void)                // la premiere interruption de ligne allume
{
    bord(); SYS_disableInts(); *(vu32*)VDP_CTRL_PORT = 0xC0000000; *(vu16*)VDP_DATA_PORT = 0; VDP_setEnable(TRUE); r1_oui = 0x8100 | VDP_getReg(1); r1_non = r1_oui & ~0x40; *(vu16*)VDP_CTRL_PORT = r1_non; *(vu16*)VDP_CTRL_PORT = 0x9202; VDP_setHIntCounter(10); VDP_setHInterrupt(TRUE); ecran = 1; SYS_enableInts();
}
static bool demo; static s32 cadence; static vu8 rythme;    // rythme : 0 jusqu'a la premiere image du niveau
static void trame_(void);
extern void son_trame(void), son_image(void), son_niveau(U16 n), son_init(void), son_essai(u16 v), son_reprend(void);
#ifdef MESURE
vu32 mvi, mvn;
#endif
static void trame(void)                    // le Z80 est arrete pendant les envois : un DMA ne doit pas commencer pendant qu il lit la cartouche (2 ms au plus, moins qu un battement)
{
    bool z = Z80_getAndRequestBus(TRUE); trame_();
    son_trame(); if (!z) Z80_releaseBus();
}
static void trame_(void)
{
    trames++;
    if (rythme)
    {
        if (!IS_PAL_SYSTEM) cadence += AVANCE;                                                  // en PAL (49,7 Hz) le jeu est deja plus lent
        if (!prets) { if (cadence > -65536) cadence -= 65536; return; }
        if (cadence >= 65536) { cadence -= 65536; return; }
    }
    if (!prets) return;
    rythme = 1;
    u8 t = GET_VCOUNTER;                   // mesure : lignes prises par l envoi (a 6 pres, le compteur recule une fois)
    const IMAGE *q = &im[tete_vue]; tete_vue ^= 1; montre(q); prets--;
    etat.duree = trames; trames = 0; etat.images = q->images; etat.position = q->position; etat.score = q->score; etat.alea_h = q->alea >> 16; etat.alea_l = q->alea;
    etat.logique = q->logique; etat.affiche = q->affiche; etat.nspr = q->nspr; etat.perdus = q->perdus; etat.manques = q->manques; etat.decor = q->decor; etat.niveau = niveau; etat.bilan = bilan; etat.envoi = (u8)(GET_VCOUNTER - t);
}
#define FINALE 16
#include "cd.h"
static void police(u16 jeu)                // caracteres des textes : un jeu pour les niveaux, un pour la fin, un pour les questions ; plus rien ne doit attendre l'affichage
{
    static u8 vu = 255; u32 t[8]; txt_jeu = jeu; if (vu == jeu) return; vu = jeu;
    for (u16 i = 0; i < TXT_N; i++)
    {
        const TXTG *g = &TXT_G[jeu][i]; if (!g->dst) break; for (u16 k = 0; k < 8; k++) t[k] = PAN_POLICE[g->car][k] & g->coul;
        SYS_disableInts(); VDP_loadTileData(t, g->dst >> 5, 1, CPU); SYS_enableInts();
    }
}
static void niveau_debut(u16 n)
{
    while (prets) ;                                                                             // plus rien en attente : le VDP est a nous
    rythme = 0; cadence = 0;
    if (n == FINALE) PAL_setColor(0, 0xEEE);                                                    // l'ecran est blanc : il le reste pendant le chargement
    ecran_non(); if (pan_k != side) pan_charge(side);
    if (cd) cd_avant(); if (n == FINALE) jeu_finale(); else { jeu_niveau(n); fondu = n == 6 ? 1000 : 0; fondupas = n == 6 ? 0 : 10; }
    if (cd) cd_niveau(n); n = niveau; police(n == 6); aff_init(T_SPR, n == 6 ? N_SPR - 16 : N_SPR);   /* fin : 16 tuiles pour le dernier message */ enc->neto = eto_n = 0; enc->defil = defilpx; enc->texte = 0; decor_debut(n); pan_ouvre();
    fondu_vu = ~fondu; memset(fond_t, 0xFF, 8); fondu_suit(); if (finale) enc->cram[0] = 0xEEE; SYS_disableInts(); enc->corps = 0; montre(enc); SYS_enableInts(); enc->nordre = 0; VDP_clearPlane(BG_A, TRUE); ecran_oui(); son_niveau(n);   // finale : blanc jusqu'a l'allumage, sinon une image a moitie noire
}
// ---- manette : boutons qui viennent d'etre enfonces
static u16 manette;
static u16 bouton(void) { JOY_update(); u16 j = JOY_readJoypad(JOY_1), n = j & ~manette; manette = j; return n; }
#define OK (BUTTON_START | BUTTON_A | BUTTON_B | BUTTON_C)
// ---- image sans logique (pause, questions, titre) : la partie reste affichee telle quelle, seuls fondu, textes et panneau suivent
static bool sat_bas;                      // table des sprites a renvoyer, sans priorite (corps_texte)
static void image_fixe(u16 textes)
{
    const IMAGE *a = enc == im ? im + 1 : im;
    enc->nordre = 0; if (sat_bas) { envoi(sat, 0xEC00, (nspr ? nspr : 1) << 2); sat_bas = FALSE; } jeu_fondu(); fondu_suit(); enc->texte = textes; enc->neto = a->neto; enc->page = a->page; enc->defil = a->defil; enc->images = a->images; enc->position = a->position;
    enc->score = a->score; enc->alea = a->alea; enc->nspr = a->nspr; enc->corps = a->corps; enc->corps_pos = a->corps_pos; pan_suit();
    SYS_disableInts(); prets++; SYS_enableInts(); enc = enc == im ? im + 1 : im; while (prets > 1) ;
}
// partie figee : le texte couvre les rangees 2 a 22, donc le corps du boss ; il est recopie dessous
static void corps_texte(void)
{
    const IMAGE *a = enc == im ? im + 1 : im;
    const u16 *t = corps_t; u16 pal = a->corps == 2 ? 0x2000 : 0, x = (a->corps_pos & 63) >> 1; s16 y = (a->corps_pos & 0x7C0) >> 6; if (y == 31) y = -1;
    if (a->corps) for (u16 k = 0; k < 12; k++, y++) for (u16 i = 0; i < 16; i++, t++) if (*t && y >= 2 && y < 23 && x + i < 28) texte[((y - 2) << 5) + x + i] = (*t | pal) & 0x7FFF;
    const CASE *e = etoc[a->page] + a->neto; u16 pr = a->corps || vol_n ? 0x7FFF : 0xFFFF;       // etoiles, volets et surtout grosses explosions : sans cela le texte en coupait la moitie. De la derniere a la premiere, comme montre
    for (u16 i = a->neto; i; i--) { e--; u16 g = e->hi - 0x4000 - 128; if (g < 21 * 64 && (g & 63) < 56) texte[g >> 1] = e->tuile & pr; }
    if (!a->corps && !vol_n) return;
    for (u16 i = 0; i < nspr; i++) sat[i].attr &= 0x7FFF;                                        // les sprites passaient devant le corps, donc devant le texte : tout en priorite basse, sauf le texte
    sat_bas = TRUE;
}
static void textes_vides(u16 jeu) { texte_efface(); corps_texte(); image_fixe(2); image_fixe(2); texte_n = 0; while (prets) ; police(jeu); }
// 0CC3 : CONTINUE ? avec compte a rebours (56 balayages par chiffre) ; 0AE3 : RETRY ? (niveau 7). Vrai : YES
static bool demande(bool compte)
{
    bool non = !compte; u16 q = compte ? 10 : 5, o = compte ? 14 : 9, t = 0; s16 c = 10; textes_vides(2);
    while (TRUE)
    {
        ecrit((q * 80 + 22) << 1, compte ? "CONTINUE ?" : "RETRY ?", 0); ecrit((o * 80 + 32) << 1, "YES", non ? 1 : 2); ecrit(((o + 2) * 80 + 32) << 1, "NO", non ? 2 : 1);
        if (compte) { texte[(q - 2) * 32 + 24] = 0; nombre(50, q, c, 0); }
        image_fixe(3); son_image(); u16 b = bouton();
        if (b & BUTTON_UP) non = FALSE; else if (b & BUTTON_DOWN) non = TRUE;
        if (b & OK) break;
        if (compte && ++t == 56) { t = 0; if (--c < 0) { non = TRUE; break; } }
    }
    textes_vides(niveau == 6); texte_efface(); texte_n = 0; return !non;                        // vide pendant le jeu : c'est aussi la grille des boulettes
}
// ---- titre (0683), reglages (4485), depart d'une partie ou d'une demo (0833)
static struct { u8 rang, niveau, atteint, morceau, fm, inverse, invincible; } reg = {4, 1, 1, 0, 2, FALSE, FALSE};   // NORMAL ; STAGE va jusqu'au niveau atteint (3BB1), MANIA vient apres la fin (3BB2)
static u16 fin_partie; static u8 demo_n;
#define T_LETTRES (T_DECOR + (TITRE_N > OMEDETO_N ? TITRE_N : OMEDETO_N))
#define LARG 28
static void mot(u16 x, u16 y, const char *c, u16 k) { u16 *d = texte + (y - 2) * 32 + x; for (; *c && x < LARG; c++, x++) *d++ = *c == ' ' ? 0 : TILE_ATTR_FULL(k == 3 ? TXT_COUL[3].pal : PAL1, TRUE, FALSE, FALSE, T_LETTRES + (k << 6) + *c - 32); }
static u32 coul_titre(u16 k) { return k == 3 ? TXT_COUL[3].coul : k == 2 ? 0xEEEEEEEE : k ? 0xFFFFFFFF : 0xBBBBBBBB; }   // blanc, bleu (magenta hors de CONFIG), cyan de la palette 1 : le jaune seul est dans la 2
static void lettres_titre(u16 k, u32 *d) { for (u16 i = 0; i < 64; i++) for (u16 l = 0; l < 8; l++) *d++ = PAN_POLICE[i][l] & coul_titre(k); }
static const u32 MASQUE_T[8] = {0x11111111UL * NOIR, 0x11111111UL * NOIR, 0x11111111UL * NOIR, 0x11111111UL * NOIR, 0x11111111UL * NOIR, 0x11111111UL * NOIR, 0x11111111UL * NOIR, 0x11111111UL * NOIR};
// ---- classement (3C54) : tout est ecrit une fois, ecran eteint ; la ligne du joueur (b58) a sa couleur a elle, qui change a chaque balayage
static const char RANGS_C[10][5] = {" 1ST", " 2ND", " 3RD", " 4TH", " 5TH", " 6TH", " 7TH", " 8TH", " 9TH", "10TH"};
static void lettres(u16 x, u16 y, const char *c, u16 n, u16 k) { for (; n; n--, x++, c++) if (*c != ' ') VDP_setTileMapXY(BG_A, TILE_ATTR_FULL(PAL1, TRUE, FALSE, FALSE, T_LETTRES + (k << 6) + *c - 32), x, y); }
static void tableau(void)
{
    lettres(8, 0, "BEST 10 PLAYERS", 15, 0); if (classe == scores[0]) lettres(8, 1, "   NORMAL MODE", 14, 3); else lettres(8, 1, "SCORE ATTACK MODE", 17, 3);
    for (u16 i = 0; i < 10; i++)
    {
        const SCORE *q = classe + i; u16 y = 4 + 2 * i, k = i == jou.b58 ? 1 : 0, x = 17; u32 v = q->score; char c = '0';
        lettres(1, y, RANGS_C[i], 4, k); lettres(17, y, &c, 1, k); do { c = '0' + v % 10; lettres(--x, y, &c, 1, k); v /= 10; } while (v);
        lettres(19, y, (const char*)q->nom, 3, k); c = '0' + q->niv; if (q->niv >= 6) lettres(23, y, "ALL", 3, k); else if (q->niv) lettres(25, y, &c, 1, k);
    }
}
static void fond_ecran(u16 image)          // 1 titre, 2 classement
{
    u32 t[8]; while (prets) ;
    rythme = 0; cadence = 0; ecran_non(); niveau = 0; finale = 0; f170a = f170b = 0; f1707 = 0; f1708 = 0; bilan = 0xFF; fondu = 0; fondupas = 50; fondumin = 0; fondumax = 1000;
    VDP_clearPlane(BG_A, TRUE); VDP_clearPlane(BG_B, TRUE);
    if (image == 2) VDP_fillTileMapRect(WINDOW, TILE_ATTR_FULL(PAL2, TRUE, FALSE, FALSE, T_NOIR), 28, 1, 12, 26); else pan_charge(HAB_TITRE);   // au classement, la droite de l'ecran est noire
    VDP_setVerticalScroll(BG_A, image == 2 ? -HAUT - 1 : -HAUT);                                 // la premiere ligne de l'image reste couverte (bas_ecran) : les lettres de la rangee 0 y perdaient leur haut
    francs = image == 2; jou.cpt5c = side == 1 ? 0 : 40; jou.bombes = 3; jou.vies = 2;            // 06A7
    VDP_fillTileMapRect(BG_B, 0, 0, 31, 28, 1);                                                 // la ligne de plus au-dessus de l'image
    if (image == 2) { VDP_loadTileData((const u32*)OMEDETO, T_DECOR, OMEDETO_N, CPU); for (u16 y = 0, i = 0; y < 25; y++) for (u16 x = 0; x < 28; x++) VDP_setTileMapXY(BG_B, OMEDETO_CARTE[i++] + T_DECOR, x, y); }
    if (image == 1) { VDP_loadTileData((const u32*)TITRE, T_DECOR, TITRE_N, CPU); for (u16 y = 0, i = 0; y < 25; y++) for (u16 x = 0; x < 28; x++) VDP_setTileMapXY(BG_B, TITRE_CARTE[i++] + T_DECOR, x, y); }
    for (u16 k = 0; k < 4; k++) for (u16 i = 0; i < 64; i++) { for (u16 l = 0; l < 8; l++) t[l] = PAN_POLICE[i][l] & (francs ? k == 1 ? 0x11111111 : k ? 0x33333333 : 0x22222222 : coul_titre(k)); VDP_loadTileData(t, T_LETTRES + (k << 6) + i, 1, CPU); }
    *(vu32*)VDP_CTRL_PORT = 0x6C000003; *(vu32*)VDP_DATA_PORT = 0; *(vu32*)VDP_DATA_PORT = 0;      // aucun sprite
    memcpy(pal, TITRE_PAL, 64); memcpy(pal + 32, SPR_PAL, 32); memcpy(pal + 48, HAB_PAL, 32);
    if (francs) { memcpy(pal, OMEDETO_PAL, 32); pal[17] = pal[18] = 0xEEE; pal[19] = 0x0EE; tableau(); }
    enc->neto = eto_n = 0; enc->defil = 0; enc->texte = 0; pan_ouvre(); texte_efface(); texte_n = 0;
    fondu_vu = ~fondu; memset(fond_t, 0xFF, 8); fondu_suit(); SYS_disableInts(); enc->corps = 0; montre(enc); SYS_enableInts(); enc->nordre = 0;
    for (u16 i = 0; i < 2; i++) { im[i].neto = 0; im[i].page = 0; im[i].defil = 0; im[i].nspr = 0; im[i].images = 0; im[i].corps = 0; }
    ecran_oui();
}
static void classement(void)               // 3D9A : fondu, puis 224 balayages ou une touche
{
    static const u16 COUL[8] = {0, 0xE00, 0x00E, 0xE0E, 0x0E0, 0xEE0, 0x0EE, 0xEEE}; u16 t;           // couleurs du texte PC-98
    etat.mode = 5; fond_ecran(2); fondupas = 30; while (fondupas) { image_fixe(0); son_image(); }
    bouton(); for (t = 0; t < 224; t++)
    {
        if (jou.b58 < 10) { pal[17] = COUL[t & 7]; fondu_vu = ~fondu; fond_t[0] = 0xFF; }
        image_fixe(0); son_image(); if (bouton()) break;
    }
    jou.b58 = 0xFF;
}
// ---- saisie du nom (3E1A) : gauche et droite choisissent, un bouton pose ; END finit, DEL efface. L'original les dessine en une case, illisible ici : trois cases, en jaune
static void image_etoiles(void)            // une image de la saisie d'apres la fin du jeu : les etoiles seules
{
    enc->nordre = 0; enc->defil = defilpx; saisie_image(); fondu_suit(); enc->texte = 4; for (u16 i = 0; i < nenv; i++) envoi(envois[i].src, envois[i].dst, envois[i].mots);
    pan_suit(); aff_ferme(); envoi(sat, 0xEC00, (nspr ? nspr : 1) << 2);
    enc->neto = neto; enc->page = etopage; enc->images = image; enc->position = position; enc->score = jou.score; enc->alea = alea; enc->nspr = nspr;
    SYS_disableInts(); prets++; SYS_enableInts(); enc = enc == im ? im + 1 : im; while (prets > 1) ;
}
// ---- sauvegarde des scores (HI_SCORE.DAT de l'original) : memoire a pile, octets impairs a partir de 200001, deux copies avec somme de controle.
// La ROM depasse 2 Mo : pendant l'acces cette memoire cache tout ce qui suit 200000. Donc ni interruption, ni Z80 (il lit la musique dans la ROM) ;
// le code et ce qu'il lit sont au debut de la ROM ou en RAM (test/sauve.sh le verifie).
// Deux blocs par copie : les scores (KOT1), puis 512 octets plus loin les reglages, le stage atteint et MANIA (CONFIG.DAT, 3BB1 et 3BB2 de l'original).
static u8 sauve_n(u16 b) { return b ? 4 + 11 : 4 + sizeof scores; }
static inline __attribute__((always_inline)) u8 *sauve_ou(u16 b, u16 i) { return !b ? (u8*)scores + i : i < 7 ? (u8*)&reg + i : i == 7 ? &cad30 : i == 8 ? &simple : i == 9 ? &side : &mania; }
static u8 sauve_octet(u16 b, u16 i) { return i < 4 ? (u8)(0x4B4F5431UL >> (24 - (i << 3))) + b : *sauve_ou(b, i - 4);   /* KOT1 ; pas de chaine ni de liste de cas : elles seraient rangees apres 2 Mo */ }
static NO_INLINE void sauve(bool ecrit)
{
    if (ecrit) { u8 v; do v = GET_VCOUNTER; while (v < 30 || v > 150); }                         // entre deux interruptions de ligne (23 et 211)
    SYS_disableInts(); bool pris = Z80_getAndRequestBus(TRUE); *(vu8*)0xA130F1 = 1;
    for (u16 b = 0; b < 2; b++) for (u16 c = 0; c < 2; c++)
    {
        vu8 *d = (vu8*)0x200001 + c * 1024 + b * 512, *m = d; u16 t = 0x5A5A, n = sauve_n(b); bool bon = TRUE;
        for (u16 i = 0; i < n; i++, m += 2) { u8 v; if (ecrit) *m = v = sauve_octet(b, i); else { v = *m; if (i < 4 && v != sauve_octet(b, i)) bon = FALSE; } t = (t << 1 | t >> 15) + v; }
        if (ecrit) { m[0] = t >> 8; m[2] = t; }
        else if (bon && m[0] == t >> 8 && m[2] == (u8)t) { m = d + 8; for (u16 i = 0; i < n - 4; i++, m += 2) *sauve_ou(b, i) = *m; break; }
    }
    *(vu8*)0xA130F1 = 0; if (!pris) Z80_releaseBus(); SYS_enableInts();
    if (!ecrit) { reg.invincible = FALSE; reg.morceau = 0; }                                      // ni le code ni le morceau essaye
}
static void saisie(u16 rang, bool fige)
{
    static const char SIGNES[45] = "[\\ABCDEFGHIJKLMNOPQRSTUVWXYZ 0123456789?!/-."; u16 d = 0, l = 2, m = etat.mode; u32 t[8]; u8 *nom = classe[rang].nom;
    texte_efface(); if (fige) corps_texte(); texte_n = 0; while (prets) ; police(3); etat.mode = 6;
    for (u16 k = 0; k < 5; k++)            // le rang tombe entre deux cases
    {
        const u32 *g = k ? PAN_POLICE[RANGS_C[rang][k - 1] - 32] : PAN_POLICE[0], *h = k < 4 ? PAN_POLICE[RANGS_C[rang][k] - 32] : PAN_POLICE[0];
        for (u16 i = 0; i < 8; i++) t[i] = (g[i] << 16 | h[i] >> 16) & PAN_ROUGE;
        SYS_disableInts(); VDP_loadTileData(t, TXT_RANG[k], 1, CPU); SYS_enableInts(); texte[9 * 32 + 3 + k] = TILE_ATTR_FULL(PAL2, TRUE, FALSE, FALSE, TXT_RANG[k]);
    }
    ecrit(0x32C, "PLEASE ENTRY YOUR NAME", 0); bouton();
    while (d < 3)
    {
        char c[6] = "     "; for (u16 i = 0; i < d; i++) c[i] = nom[i];
        if (l > 1) c[d] = SIGNES[l];
        ecrit((11 * 80 + 26) << 1, c, 2); if (l < 2) ecrit((11 * 80 + 26 + 2 * d) << 1, l ? "DEL" : "END", 3); if (fige) image_fixe(4); else image_etoiles(); son_image();
        u16 b = bouton(); if (b & BUTTON_RIGHT) l = l == 43 ? 0 : l + 1; else if (b & BUTTON_LEFT) l = l ? l - 1 : 43;
        else if (b & OK) { if (l > 1) nom[d++] = SIGNES[l]; else if (l) { if (d) d--; } else while (d < 3) nom[d++] = ' '; }
    }
    texte_efface(); if (fige) corps_texte(); for (u16 i = 0; i < 2; i++) if (fige) image_fixe(4); else image_etoiles();
    texte_n = 0; while (prets) ; police(niveau == 6); etat.mode = m;
}
// ---- ouverture (B889), au demarrage seulement : la scene du niveau 0, jouee par le moteur du jeu sans vaisseau, puis les deux ideogrammes et le fond du titre.
// L'image y est centree, 48 points a droite (1524 = -6) : plans decales, sprites aussi (dans la table) ; a droite la fenetre, a gauche les colonnes 28 a 31 du plan A
// (noires, devant tout) et une colonne de 7 sprites noirs sur les 16 premiers points cachent le reste des plans. Durees en balayages : emulation/ouverture.py et ouverture2.py
#define T_MASQUE (T_SPR + N_SPR - 8)
#define T_PLUS   (T_LETTRES + 256)         // tuiles du fond du titre que le titre n'a pas ; les lettres et le titre gardent leur place
#define NOIRE    TILE_ATTR_FULL(PAL2, TRUE, FALSE, FALSE, T_NOIR)
static bool enchaine;                      // le titre suit l'ouverture : tout est deja en memoire video
static const u8 *ch_src; static u16 ch_dst, ch_n; static bool ch_carte;   // tuiles a envoyer, 128 par image ; la carte (dans cases) part apres elles, d'un coup
#define glisse ((u16(*)[2])bal_t[0])      // tampon des tuiles composees, libre pendant l'ouverture
#define MASQUE(i, s) 128 + 32 * i, 0x0700 | s, TILE_ATTR_FULL(PAL2, TRUE, FALSE, FALSE, T_MASQUE), 128
static const u16 MASQUES[32] = {MASQUE(0, 1), MASQUE(1, 2), MASQUE(2, 3), MASQUE(3, 4), MASQUE(4, 5), MASQUE(5, 6), MASQUE(6, 7), 0, 0, 0, 1};   // le huitieme, hors de l'ecran, ferme la chaine
static void ouv_part(u16 dx)               // l'image prete part ; dx : decalage vers la droite
{
    u16 *g = glisse[enc != im]; g[0] = g[1] = dx; envoi(g, 0xE800, 2);
    SYS_disableInts(); prets++; SYS_enableInts(); enc = enc == im ? im + 1 : im; while (prets > 1) ;
}
static void ouv_images(u16 n, u16 dx)      // n balayages sans logique
{
    while (n--)
    {
        enc->nordre = 0; enc->neto = 0; enc->texte = 0; enc->defil = 0; enc->nspr = 7; enc->images = 0; jeu_fondu(); fondu_suit(); if (dx > 32) envoi(MASQUES, 0xEC00, 32); else envoi(MASQUES + 28, 0xEC00, 4);   // plus pres, les colonnes noires suffisent
        if (ch_n) { u16 k = ch_n > 128 ? 128 : ch_n; envoi(ch_src, ch_dst << 5, k << 4); ch_src += k << 5; ch_dst += k; ch_n -= k; }
        else if (ch_carte) { ch_carte = FALSE; envoi(cases, 0xE000, 1024); }
        else pan_suit();
        son_image(); ouv_part(dx);
    }
}
static void ouv_carte(const u16 *c, u16 base, u16 plus)   // c = 0 : tout noir ; les tuiles de la carte a partir de TITRE_N sont en T_PLUS (plus)
{
    u16 *d = (u16*)cases; for (u16 i = 0; i < 1024; i++) d[i] = NOIRE;
    if (c) for (u16 y = 0; y < 25; y++) for (u16 x = 0; x < 28; x++) { u16 m = *c++; d[(y << 5) + x] = m + (plus && (m & 0x7FF) >= TITRE_N ? T_PLUS - TITRE_N : base); }
    ch_carte = TRUE;
}
static void ouv_charge(const u8 *s, u16 dst, u16 n, u16 *t) { ch_src = s; ch_dst = dst; ch_n = n; n = (n + 127) >> 7; ouv_images(n, 48); *t -= n; }
static void ouv_palette(const u16 *p, u16 n) { memcpy(pal, p, n); fondu_vu = ~fondu; fond_t[0] = 0xFF; }
// ouverture : croiseur et explosions precalcules (oracle/film.py), dans le plan A ; leurs sprites sont retires de la table, ceux de devant passent en priorite haute
vu16 film_faux;
static void film_suit(u16 n)
{
    enc->film = 0; if (n < FILM_DEB || n >= FILM_FIN) return;
    const u32 *t = FILM + ((n - FILM_DEB) << 1); const u16 *f = (const u16*)((const u8*)FILM + t[0]); const u8 *src = FILM_T + t[1];
    u16 ns = satp - sat, k = f[1], r = f[2]; if (f[0] && f[0] != ns) film_faux++;                                      // essais : la table n'est pas celle prevue
    for (u16 i = 0; i < k; i++) sat[i].attr |= 0x8000;
    f += 3; if (r) { SPR *d = sat + f[0]; for (u16 i = 0; i < r; i++) { u16 a = f[1], b = i + 1 < r ? f[2] : ns; for (; a < b; a++) { u16 tl = d->tl; *d = sat[a]; d->tl = (tl & 0xFF) | (d->tl & 0xFF00); d++; } f += 2; } satp = d; }
    for (r = *f++; r; r--, f += 2) { envoi(src, (T_DECOR + f[0]) << 5, f[1] << 4); src += f[1] << 5; }
    const u32 *occ = (const u32*)f; f += 50; enc->film = f;                                    // les etoiles cachees : sous une case du film, elles l'effaceraient
    CASE *e = etoc[etopage], *d = e; for (u16 i = neto; i; i--, e++) { u16 c = (e->hi - 0x4000) >> 1; if (!(occ[c >> 5] >> (c & 31) & 1)) *d++ = *e; } neto = d - etoc[etopage];
}
#define PORT_FIN 208                       // auteur du portage : arrive avec le fondu de la scene (67 images), reste 2,5 s, puis 7 pas de 4 images vers le noir ; efface avant le premier texte de l'original
static bool ouverture(void)                // vrai : passee avec un bouton (dans la scene seulement, comme l'original)
{
    u16 n = 0, vu = 0, t; etat.mode = 7; ecran_non(); rythme = 0; cadence = 0; pan_charge(HAB_TITRE);
    u8 c30 = cad30; cad30 = 0; demo = FALSE; f1707 = 0; f1708 = 0; rang = 4; alea = 1; zik(-2); jeu_partie(); jeu_niveau(0); cad30 = c30; police(4); fondu = 0; fondupas = 15; aff_init(T_SPR, N_SPR - 8); enc->neto = eto_n = 0; enc->defil = 0; enc->texte = 0; decor_debut(0); pal[30] = 0xEEE; pal[31] = 0x00E;   // blanc (auteur du portage) puis jaune, et rouge purs des textes, couleurs que ce decor n'emploie pas
    VDP_clearPlane(BG_A, TRUE); VDP_fillTileMapRect(BG_A, NOIRE, 28, 0, 4, 32); VDP_fillTileMapRect(WINDOW, NOIRE, 28, 1, 12, 26); VDP_setWindowOnRight(3);
    for (u16 i = 0; i < 8; i++) VDP_loadTileData((const u32*)MASQUE_T, T_MASQUE + i, 1, CPU);
    VDP_setHorizontalScroll(BG_A, 48); VDP_setHorizontalScroll(BG_B, 48); fondu_vu = ~fondu; memset(fond_t, 0xFF, 8); fondu_suit(); envoi(MASQUES, 0xEC00, 32); SYS_disableInts(); enc->corps = 0; montre(enc); SYS_enableInts(); enc->nordre = 0; bouton(); ecran_oui(); son_niveau(0);
    while (TRUE)
    {
        u16 t0 = trames; if (bouton() & OK) { while (prets) ; im[0].film = im[1].film = 0; return TRUE; }
        touche = 0; enc->nordre = 0; enc->defil = defilpx; jeu_image(); son_image(); jeu_anime(); film_suit(image - 1); bool fini = bilan_suit();
        if (n >= PORT_FIN && n <= PORT_FIN + 28 && !((n - PORT_FIN) & 3)) { u16 v = 6 - ((n - PORT_FIN) >> 2); pal[30] = n == PORT_FIN + 28 ? 0x0EE : v * 0x222; fondu_vu = ~fondu; fond_t[0] = 0xFF; }
        fondu_suit();
        t = (texte[7 * 32 + 8] ? 1 : 0) | (texte[8 * 32 + 1] ? 2 : 0) | (texte[9 * 32 + 7] ? 4 : 0); enc->texte = t | vu ? 0x10 | t | vu : 0; vu = t;   // une ligne effacee part une derniere fois
        if (n < PORT_FIN + 28) enc->texte |= 0x18; else if (n < PORT_FIN + 30) enc->texte |= 0x30;
        decor_suit(); for (u16 i = 0; i < nenv; i++) envoi(envois[i].src, envois[i].dst, envois[i].mots);
        aff_ferme(); u16 k = nspr ? nspr : 1; if (k > 73) k = 73;
        { SPR *s = sat; for (u16 i = 8; i < 8 + k; i++, s++) { ((u8*)&s->tl)[1] = i; s->x += 48; } ((u8*)&s[-1].tl)[1] = 0; }   // chaine decalee de 7 ; aff_init la remettra en ordre
        envoi(MASQUES, 0xEC00, 28); envoi(sat, 0xEC00 + 56, k << 2);
        enc->neto = neto; enc->page = etopage; enc->images = ++n; enc->position = position; enc->score = 0; enc->alea = alea; enc->nspr = nspr; enc->perdus = aff_perdus; enc->manques = aff_manques; enc->logique = trames - t0; enc->affiche = 0;
        lourde = 0; ouv_part(48); if (fini) break;
    }
    while (prets) ; im[0].film = im[1].film = 0; { const u16 *f = (const u16*)((const u8*)FILM + FILM[(FILM_FIN - FILM_DEB) << 1]); f += 3 + (f[2] << 1); f += 1 + (*f << 1); enc->film = f + 50; }   // ecran blanc : les cases du film s'en vont
    // ecran blanc : 75 balayages avant le premier fondu (60 d'attente, le reste a preparer les images)
    t = 75; ouv_carte(0, 0, 0); ouv_images(2, 48); t -= 2; while (prets) ; im[0].film = im[1].film = 0; ouv_charge(IDEO, T_DECOR, IDEO0_N + IDEO1_N, &t); while (prets) ; ouv_carte(IDEO0_CARTE, T_DECOR, 0); ouv_images(1, 48); t--; ouv_palette(IDEO_PAL[0], 32); ouv_images(t, 48);
    fondumin = 1000; fondupas = -50; ouv_images(60, 48);
    for (u16 k = 1; k < 16; k++) { ouv_palette(IDEO_PAL[k], 32); ouv_images(3, 48); }
    ouv_images(13, 48); while (prets) ; ouv_carte(IDEO1_CARTE, T_DECOR + IDEO0_N, 0);
    for (u16 k = 1; k < 16; k++) { ouv_palette(IDEO_PAL[k], 32); ouv_images(3, 48); }
    ouv_images(5, 48);
    // blanc de nouveau, 29 balayages : le fond du titre, le titre lui-meme et ses lettres prennent la place des ideogrammes
    t = 29; fondu = 4000; fondumax = 4000; fondupas = 0; ouv_carte(0, 0, 0); ouv_images(2, 48); t -= 2; memcpy(pal + 48, HAB_PAL, 32); ouv_palette(TITRE_PAL, 64); ouv_charge(TITRE, T_DECOR, TITRE_N, &t); ouv_charge(FOND_TITRE, T_PLUS, FTITRE_N, &t);
    for (u16 k = 0; k < 4; k++) { while (prets) ; lettres_titre(k, (u32*)cases); ouv_charge((const u8*)cases, T_LETTRES + (k << 6), 64, &t); }
    while (prets) ; ouv_carte(FTITRE_CARTE, T_DECOR, 1); jou.cpt5c = side == 1 ? 0 : 40; jou.bombes = 3; jou.vies = 2; pan_debut(); panneau(); memset(pan_fait, 0, sizeof pan_fait); ouv_images(t, 48);
    fondumin = 1000; fondupas = -60; ouv_images(50, 48); ouv_images(10, 48); zik(-1);
    for (u16 k = 0; k < 7; k++) { if (k == 5) VDP_setWindowOnRight(3); if (k == 6) VDP_setWindowOnRight(4); ouv_images(2, 48 - (k << 3)); }   // l'image glisse a sa place
    while (prets) ; ouv_carte(TITRE_CARTE, T_DECOR, 0); ouv_images(5, 0); enchaine = TRUE; return FALSE;
}
static void titre_suit(void)               // meme etat qu'apres fond_ecran(1), sans eteindre : la carte du titre est deja la, le cadre du panneau arrive
{
    while (prets) ; niveau = 0; finale = 0; f170a = f170b = 0; bilan = 0xFF; fondu = 1000; fondupas = 0; fondumin = 0; fondumax = 1000; texte_efface(); texte_n = 0;
    clign = 0; enc->nordre = 0; enc->neto = 0; enc->texte = 0; enc->defil = 0; enc->nspr = 0; envoi(MASQUES + 28, 0xEC00, 4); for (u16 y = 0; y < 26; y++) envoi(HABI->carte[0] + y * 12, 0xF000 + ((y + 1) << 7) + 56, 12);
    VDP_setWindowOnRight(6); SYS_disableInts(); prets++; SYS_enableInts(); enc = enc == im ? im + 1 : im; while (prets) ;     // toujours changer de tampon : l'interruption, elle, en change
    for (u16 i = 0; i < 2; i++) { im[i].neto = 0; im[i].page = 0; im[i].defil = 0; im[i].nspr = 0; im[i].images = 0; }
}
static u16 titre(void)                     // 43D6 ; 0 NORMAL, 1 SCORE, 2 CONFIG, 3 PLAY INTRO (EXIT dans l'original), 4 : rien touche en 560 balayages, demo
{
    static const char *const M[4] = {"NORMAL MODE", "SCORE  MODE", "  CONFIG   ", "PLAY INTRO "}; u16 s = 0, t = 0, k = 0;
    static const u8 CODE[8] = {BUTTON_UP, BUTTON_UP, BUTTON_DOWN, BUTTON_DOWN, BUTTON_LEFT, BUTTON_RIGHT, BUTTON_LEFT, BUTTON_RIGHT};   // invincible (ajout du portage) ; le refaire l'enleve
    etat.mode = 4; if (enchaine) titre_suit(); else fond_ecran(1); enchaine = FALSE; while (fondupas) { image_fixe(0); son_image(); }
    etat.mode = 3; bouton();
    while (TRUE)
    {
        mot(11, 22, t & 16 ? "           " : M[s], 0); if (cd) mot(1, 22, "MEGA-CD", 3); mot(9, 2, reg.invincible ? "INVINCIBLE" : "          ", 3); image_fixe(2); son_image();
        if (etat.direct || ++t >= 560) return 4;
        u16 b = bouton(); if (b & BUTTON_UP && s) { s--; t = 0; } if (b & BUTTON_DOWN && s < 3) { s++; t = 0; }
        u16 c = b & (BUTTON_UP | BUTTON_DOWN | BUTTON_LEFT | BUTTON_RIGHT);
        if (c) { t = 0; if (c == CODE[k]) k++; else k = c == BUTTON_UP ? k == 2 ? 2 : 1 : 0; if (k == 8) { k = 0; s = 0; reg.invincible = !reg.invincible; } }
        if (b & OK) return s;
    }
}
// CONFIG garde les places de l'original : ce qui deborde sur le panneau (colonnes 28 et suivantes) ou hors des rangees de texte est en sprites
static void mot_config(u16 x, u16 y, const char *c, u16 k)
{
    for (; *c; c++, x++)
        if (x < LARG && y >= 2 && y <= 22) { char u[2] = {*c, 0}; mot(x, y, u, k); }
        else if (*c != ' ') { SPR *d = sat + nspr++; d->y = 128 + HAUT + (y << 3); d->tl = nspr; d->attr = TILE_ATTR_FULL(PAL1, TRUE, FALSE, FALSE, T_LETTRES + (k << 6) + *c - 32); d->x = 128 + (x << 3); }
}
static void pan_envoi(const u16 *c, u16 pas, u16 n)   // cadre du panneau, ecran allume : n rangees en une image
{
    while (prets) ; enc->nordre = 0; enc->texte = 2; for (u16 y = 0; y < n; y++, c += pas) envoi(c, 0xF080 + (y << 7) + 56, 12);
    SYS_disableInts(); prets++; SYS_enableInts(); enc = enc == im ? im + 1 : im; while (prets) ;
}
static void reglages(void)
{
    static const u8 COL[9] = {18, 23, 18, 22, 22, 22, 23, 22, 0};
    static const char *const RANGS_T[6] = {"VERY EASY", "  EASY   ", " NORMAL  ", "  HARD   ", "VERY HARD", " MANIA   "};
    static const char *const MORCEAUX[15] = {"OPENING DEMO", "SKY IS WELL SUPPLIED WITH", "RAY FUTURE", "HIJACK", "SILENT CORONY", "INTO THE LAST BATTLE", "-", "GIGANTIC GIRDNER", "TRY", "ENDING",
        "YOU ARE THE BEST SHOOTER!", "STAGE CLEAR", "GLASSES OF LOVE EYES", "E.N.K.A.", "TOP OF ATTACKER"};
    static const char *const L[9] = {"RANK", "TRIGGER SWAP", "KEY", "FRAME RATE", "EFFECT", "SIDE", "STAGE", "SOUND TEST", "EXIT"};
    static const char *const SI[3] = {"TEXT     ", "GRAPHIC 1", "GRAPHIC 2"}; bool fin = FALSE; u16 s = 0;
    // FM MODE (AUTO, MONO, STEREO) retire a la demande de l'utilisateur : toujours la version stereo ; reg.fm ne sert plus, garde pour la place dans la sauvegarde
    // 0789 : le titre reste derriere, a demi eteint, sans les textes du panneau ; la ligne choisie en cyan, les autres en bleu
    zik(-2); texte_efface(); francs = 2; fondu = 500; fondupas = 0; fondu_vu = ~fondu; fond_t[0] = 0xFF; image_fixe(2); pan_envoi(HABI->carte[2], 12, 26);
    memset(pan_voulu, ' ', 36); while (prets) ; bouton(); etat.mode = 4;
    while (!fin)
    {
        char n[3] = {'0' + reg.morceau / 10, '0' + reg.morceau % 10, 0}, v[2] = {'0' + reg.niveau, 0}; u16 g = strlen(MORCEAUX[reg.morceau]);
        const char *V[9] = {RANGS_T[reg.rang >> 1], reg.inverse ? "ON " : "OFF", reg.inverse ? "A BOMB B SHOT" : "A SHOT B BOMB", cad30 ? "30" : "60", simple ? "SIMPLE" : "NORMAL", SI[side], v, n, ""};
        while (prets) ; nspr = 0; mot_config(19, 1, "CONFIG", 0); for (u16 i = 0; i < 9; i++) { u16 k = i == s ? 2 : 1; mot_config(i == 8 ? 21 : 10, 5 + 2 * i, L[i], k); mot_config(COL[i], 5 + 2 * i, V[i], k); }
        mot(0, 20, "                            ", 0); mot_config((40 - g) >> 1, 20, MORCEAUX[reg.morceau], s == 7 ? 2 : 1); sat[nspr - 1].tl = 0; sat_bas = TRUE;
        image_fixe(2); u16 b = bouton(); s16 d = b & BUTTON_RIGHT ? 1 : b & BUTTON_LEFT ? -1 : 0;
        if (b & BUTTON_UP && s) s -= s == 3 ? 2 : 1; if (b & BUTTON_DOWN && s < 8) s += s == 1 ? 2 : 1;   // KEY : le clavier du PC-98 ; ici la ligne ne fait que montrer les boutons
        if (d) switch (s)
        {
            case 0: { s16 x = reg.rang + 2 * d; if (x >= 0 && x <= (mania ? 10 : 8)) reg.rang = x; break; }
            case 1: reg.inverse = !reg.inverse; break;
            case 3: cad30 ^= 1; break;
            case 4: simple ^= 1; break;
            case 5: { s16 x = side + d; if (x >= 0 && x <= 2) side = x; break; }
            case 6: { s16 x = reg.niveau + d; if (x >= 1 && x <= (s16)reg.atteint) reg.niveau = x; break; }
            case 7: { s16 x = reg.morceau + d; if (x >= 0 && x <= 14) reg.morceau = x; break; }
        }
        if (b & OK) { if (s == 7) zik(reg.morceau); else if (s == 8) fin = TRUE; }
        if (b & BUTTON_START) fin = TRUE;
    }
    zik(-2);
}
static void partie_debut(u16 n) { f1708 = 1; cd_ordre(C_PARTIE); jeu_partie(); record = classe[0].score; jeu_armes(n); pan_credit = '0' + credits; niveau_debut(n); }
static void accueil(void)                  // jusqu'au depart d'une partie ou d'une demo
{
    static const u8 DEMOS[4] = {1, 2, 4, 7}; static bool deja; u16 c;
    if (deja) { zik(-2); if (!demo) sauve(TRUE); }                                               // stage atteint, MANIA
    credits = 5; pan_credit = '5'; classe = scores[0]; record = classe[0].score;
    exp_court = ecl_court = vol_on = 0; bool passe = !deja && ouverture(); exp_court = ecl_court = vol_on = 1;       // l'ouverture precalculee (film_suit) retire des rangs exacts de la table : aucun allegement ne doit la changer
    if (passe) { zik(-2); ecran_non(); VDP_setHorizontalScroll(BG_A, 0); VDP_setHorizontalScroll(BG_B, 0); VDP_setWindowOnRight(6); pan_carte(); }   // B66A : passee, silence et titre en fondu
    deja = TRUE; jou.score = 0;
    while ((c = titre()) == 2 || c == 3) if (c == 2) { reglages(); sauve(TRUE); } else { deja = FALSE; accueil(); return; }   // EXIT : l'original rend la main au DOS ; ici tout recommence a l'ouverture, reglages gardes
    demo = c == 4; etat.mode = demo ? 0 : 2;
    if (demo) { rang = 4; alea = 0x84A769D3; f1707 = 0x80; classe = scores[DEMOS[demo_n & 3] == 7]; partie_debut(DEMOS[demo_n & 3]); demo_n++; }
    else { rang = reg.rang; f1707 = reg.invincible; credits = 4;                                            // bit 0 : prevu par l'original
        classe = scores[c == 1]; partie_debut(c == 1 ? 7 : reg.niveau); }
}
static void retour(void) { if (demo) zik(-2); classement(); accueil(); }                                  // 0703 : apres chaque partie et chaque demo, le classement
static const U8 *const TRACES[4] = {TRACE1, TRACE2, TRACE4, TRACE7};
// 0A11 : plus de vaisseau. CONTINUE ? s'il reste un credit ; sinon GAME OVER pendant 280 images, la partie continuant sans joueur
static void perdu(void)
{
    if (!demo)
    {
        fondumin = 900; fondupas = -10; u16 q = classe_entre(); if (q != 0xFF) { saisie(q, TRUE); sauve(TRUE); } zik(-1);     // 3062 : le nom se saisit des la perte du dernier vaisseau, avant CONTINUE ?
        if (credits && demande(TRUE)) { credits--; pan_credit = pan_voulu[35] = '0' + credits; son_reprend(); cd_ordre(C_REPREND); jeu_reprend(); return; }
        zik(12);
    }
    f170b |= 0x40; f170a |= 0x40; jou.invinc = 1; jou.mort = 1; fin_partie = 280;
}
static bool pause(void)                    // vrai : le niveau recommence
{
    if (niveau == 7) { if (!demande(FALSE)) return FALSE; partie_debut(7); return TRUE; }
    do { image_fixe(texte_n && texte_n != 0xFF ? 2 : 0); son_image(); } while (!(bouton() & OK)); return FALSE;
}
// ---- enchainement (0BFC) : 1 a 5, puis la fin (6) ; ensuite (3E90) la saisie du nom sur un champ d'etoiles, le classement et le titre
static void conseil(void)                  // BBA2 : fini en VERY EASY, 280 balayages, clignotant, sur l'ecran noir
{
    u16 avant[64]; memcpy(avant, pal, 128); texte_efface(); police(5); memset(pal, 0, 128); pal[(TXT_COUL[0].pal << 4) + (TXT_COUL[0].coul & 15)] = 0xEEE; fondu = 1000; fondupas = 0; fondu_vu = ~fondu; memset(fond_t, 0xFF, 8);
    VDP_clearPlane(BG_A, TRUE); VDP_clearPlane(BG_B, TRUE); sat[0].y = 0; ((u8*)&sat[0].tl)[1] = 0; nspr = 1; sat_bas = TRUE; for (u16 i = 0; i < 2; i++) im[i].neto = im[i].corps = 0;
    static const u16 NOIRES[12] = {[0 ... 11] = TILE_ATTR_FULL(PAL2, TRUE, FALSE, FALSE, T_NOIR)}; pan_envoi(NOIRES, 0, 25); clign = 2;   // l'image est eteinte dans l'original : il ne reste que les textes
    for (u16 i = 0; i < 280; i++) { if (eteint()) texte_efface(); else ecrit(0x510, "LET'S TRY NORMAL RANK!", 0); image_fixe(2); son_image(); }
    texte_efface(); memset(pal, 0, 128); fondu_vu = ~fondu; memset(fond_t, 0xFF, 8); image_fixe(2); image_fixe(2); pan_envoi(HABI->carte[0], 12, 26); clign = 0; texte_n = 0; fondu = 0;
    ((u8*)&sat[0].tl)[1] = 1;                                                                   // chaine des sprites de ce tampon retablie : sinon une image sur deux n'avait que son premier sprite
    memcpy(pal, avant, 128);                                                                    // la saisie du nom revient en fondu : sans ces couleurs elle restait noire
}
static bool suite(void)
{
    if (demo) { while (prets) ; retour(); return TRUE; }                                         // 0C05 : une demo finie passe au classement, sans attendre la fin des touches enregistrees
    if (niveau <= 5) { if (reg.atteint < niveau + 1 && niveau < 5) reg.atteint = niveau + 1; niveau_debut(niveau < 5 ? niveau + 1 : FINALE); return FALSE; }
    cd_quitte(); while (prets) ; for (u16 i = niveau == 7 ? 32 : 178; i; i--) { VDP_waitVBlank(FALSE); son_image(); }
    if (niveau == 6) { if (rang) mania = 1; else conseil(); }                                   // BB93
    u16 q = classe_entre();
    if (q != 0xFF)
    {
        zik(10); rythme = 0; cadence = 0; ecran_non(); saisie_debut(); VDP_clearPlane(BG_A, TRUE); if (niveau == 6) VDP_clearPlane(BG_B, TRUE);
        enc->nordre = 0; enc->neto = eto_n = 0; enc->texte = 0; enc->defil = defilpx; fondu_vu = ~fondu; memset(fond_t, 0xFF, 8); fondu_suit(); SYS_disableInts(); enc->corps = 0; montre(enc); SYS_enableInts(); enc->nordre = 0; ecran_oui();
        saisie(q, FALSE); sauve(TRUE); f1707 &= ~0x20;
    }
    retour(); return TRUE;
}
#ifdef MESURE
vu32 mes[12]; static u16 mt;
#define M(i) { u16 h_ = heure(); mes[i] += ecart(h_, mt); mt = h_; }
#else
#define M(i)
#endif
static inline u16 ecart(u16 a, u16 b) { s16 d = a - b; return d < 0 ? 0 : d; }
static inline u16 heure(void) { u8 v = GET_VCOUNTER; return mulu((u16)vtimer, 262) + (v >= 224 ? v - 224 : v + 38); }    // en lignes, 262 par trame (a 5 pres pendant le retour de trame) ; quelques cycles seulement

// FRAME RATE 30 : l'image d'avant reste, seuls fondu, textes, panneau et decor en avance suivent. Vrai : niveau fini
static bool textes_jeu(void)
{
    bool fini = bilan_suit() && (demo ? !etat.direct : !(f1707 & 0x80)); fondu_suit();
    if (message) { if (eteint()) { for (u16 i = 4; i < 26; i++) texte[10 * 32 + i] = 0; } else ecrit(0x790, "LET'S PLAY `abcMANIA!!", 1); texte_n = 0xFF; }
    enc->texte = texte_n ? niveau == 6 || bilan == 0xFF ? 2 : 1 : 0; if (texte_n && texte_n != 0xFF) texte_n--; return fini;
}
static bool image_passee(u16 n)
{
    const IMAGE *a = enc == im ? im + 1 : im; jeu_passe(); son_image(); bool fini = textes_jeu(); enc->defil = a->defil; enc->decor = 0; decor_suit(); pan_suit();
    enc->neto = a->neto; enc->corps = a->corps; enc->corps_pos = a->corps_pos; enc->page = a->page; enc->images = n; enc->position = position; enc->score = jou.score; enc->alea = alea; enc->nspr = nspr; enc->perdus = aff_perdus; enc->manques = aff_manques; enc->affiche = 0;
    SYS_disableInts(); prets++; SYS_enableInts(); enc = enc == im ? im + 1 : im; while (prets > 1) ; return fini;
}
static u8 touches(u16 j)
{
    u16 tir = BUTTON_A | BUTTON_C, bombe = BUTTON_B; if (reg.inverse) { tir = BUTTON_B; bombe = BUTTON_A | BUTTON_C; }
    return (j & BUTTON_UP ? 1 : 0) | (j & BUTTON_DOWN ? 2 : 0) | (j & BUTTON_LEFT ? 4 : 0) | (j & BUTTON_RIGHT ? 8 : 0) | (j & tir ? 0x10 : 0) | (j & bombe ? 0x20 : 0);
}
#include "cd_image.h"
#define FIN_PARTIE if (f170b & 0x40) { if (f170b & 0x3F || !--fin_partie) { retour(); n = 0; } } else if (!(f1708 & 1)) perdu();
int main(bool dur)
{
    u16 n = 0, limite = 1989, b_garde = 0; ecran_non();                                                     // rien a voir avant l'ouverture, qui rallume
    VDP_setScreenWidth320(); VDP_setPlaneSize(32, 32, FALSE); VDP_setBGAAddress(0xC000); VDP_setBGBAddress(0xE000); VDP_setHScrollTableAddress(0xE800); VDP_setSpriteListAddress(0xEC00); VDP_setWindowAddress(0xF000); VDP_setScrollingMode(HSCROLL_PLANE, VSCROLL_PLANE); DMA_setMaxTransferSize(0); MEM_free(dmaDataBuffer); dmaDataBuffer = NULL; MEM_free(dmaQueues); dmaQueues = NULL; cases = MEM_alloc(2048); texte = MEM_alloc(1344); im = enc = MEM_alloc(2 * sizeof(IMAGE));   /* ordre voulu : deux trous, l'un de 6036 octets, l'autre de 3828 (test/memoire.sh) */ memset(im, 0, 2 * sizeof(IMAGE)); memset(cases, 0, 2048); bal_t[0] = MEM_alloc(2 * MAXCOMP * 32); bal_t[1] = bal_t[0] ? bal_t[0] + MAXCOMP * 8 : NULL; corps_t = (U16*)vdpSpriteCache; etat.libre = MEM_getFree();   // le cache de sprites de SGDK (768 octets), son tampon (2 Ko) et sa file de DMA ne servent plus apres le demarrage
    VDP_loadTileData((const u32*)ETOILES, T_ETO, ETOILES_N, DMA); eto_tuile = TILE_ATTR_FULL(PAL2, 0, 0, 0, T_ETO); VDP_loadTileData((const u32*)FUMEES, T_FUM, FUMEE_N, DMA); fum_tuile = TILE_ATTR_FULL(PAL2, 0, 0, 0, T_FUM);
    u32 noir[8]; for (u16 i = 0; i < 8; i++) noir[i] = 0x11111111UL * NOIR; VDP_loadTileData(noir, T_NOIR, 1, CPU);
    VDP_setWindowOnRight(6); VDP_setWindowOnTop(1); VDP_setVerticalScroll(BG_A, -HAUT);                                        // a droite : en paires de colonnes (12 colonnes)
    VDP_fillTileMapRect(WINDOW, TILE_ATTR_FULL(PAL2, TRUE, FALSE, FALSE, T_NOIR), 0, 0, 40, 1); VDP_fillTileMapRect(WINDOW, TILE_ATTR_FULL(PAL2, TRUE, FALSE, FALSE, T_NOIR), 0, 1, 28, 1);                    // la rangee 0 ; les invisibles portent des caracteres (gen/decor.py)
    SYS_setVIntCallback(trame); SYS_setHIntCallback(bas_ecran);
    enc->nordre = 0; envoi(texte + 12 * 32, 0xC000 + 14 * 64, 9 * 32); envoi(texte, 0xC000 + 2 * 64, 21 * 32); envoi(texte + 3 * 32, 0xC000 + 5 * 64, 12 * 32);
    envoi(texte + 3 * 32 + 3, 0xC000 + 5 * 64 + 6, 22); envoi(texte + 9 * 32 + 3, 0xC000 + 11 * 64 + 6, 5); envoi(texte + 9 * 32 + 13, 0xC000 + 11 * 64 + 26, 5); for (u16 i = 0; i < 3; i++) envoi(texte + (7 + i) * 32 + 1, 0xC000 + (9 + i) * 64 + 2, 22);
    for (u16 i = 0; i < 9; i++) o_texte[i] = enc->o[i]; enc->nordre = 0;
    JOY_setSupport(PORT_1, JOY_SUPPORT_3BTN); JOY_setSupport(PORT_2, JOY_SUPPORT_OFF);           // une lecture courte
    cd_demarre(); son_init(); exp_on = ray_on = exp_court = vol_on = ecl_court = 1; corps_on = corps_t != NULL; sauve(FALSE); accueil(); trames = 0;
    while (TRUE)
    {
        if (etat.son && !cd_vol) son_essai(etat.son);
        if (etat.essai && !cd_vol)                   // test/niveaux.sh : un niveau entier, joueur invincible (bit 0 de 1707, prevu par le jeu), touches du niveau 1
        {
            f1707 = 0x81; f1708 = 1; alea = (u32)etat.graine_h << 16 | etat.graine_l; jeu_partie(); niveau_debut(etat.essai);
            static const s8 ARMES[8][4] = {{0,-1,0,0},{0,-1,0,0},{1,1,1,0},{2,1,1,0},{3,2,0,2},{4,2,0,2},{5,0,0,0},{6,3,0,1}}; const s8 *w = ARMES[etat.essai];   // comme les references
            jou.arme = w[0]; jou.sub = w[1]; jou.tarme = w[2]; jou.tsub = w[3]; etat.essai = 0; n = 0; limite = etat.limite; aff_perdus = aff_manques = 0;
        }
        if (cd_vol) goto recoit;
        M(0) u16 b = bouton() | b_garde, j = manette, t0, t1; b_garde = 0; M(1)
        if (demo)
        {
            if (etat.direct) { if (n >= limite) { while (prets) ; if (etat.mode != 1) { etat.mode = 1; zik(-1); } VDP_waitVBlank(FALSE); son_image(); continue; } }   // essais : on s'arrete la
            else if (b & OK || n >= 14000) { retour(); n = 0; continue; }
            touche = TRACES[(demo_n - 1) & 3][n];
        }
        else
        {
            if (b & BUTTON_START && !(f170b & 0x40)) { if (pause()) n = 0; continue; }
            touche = touches(j);
        }
        if (cd)                           // la meme image, jouee par l'autre processeur (cd.h)
        {
            if (etat.saut) { etat.saut = 0; f170a |= 1; cd_ordre(C_FIN_BOSS); fin_boss(); }
            cd_lance(TRUE);
        recoit:
            if (!cd_recoit()) { while (prets) ; retour(); n = 0; continue; }                      // il ne repond plus : on continue sans lui
            bool fini = cd_fin && (demo ? !etat.direct : !(f1707 & 0x80)); n++;
            bool seul = fini || etat.essai || etat.son || etat.saut || (!etat.direct && (f170b & 0x40 ? f170b & 0x3F || fin_partie <= 1 : !(f1708 & 1)));
            if (!seul)                    // l'image suivante part tout de suite ; pendant ce temps, celle-ci est preparee pour l'ecran
            {
                u16 b = bouton(), j = manette;
                if (demo) { if (etat.direct ? n >= limite : (b & OK || n >= 14000)) { seul = TRUE; b_garde = b; } else touche = TRACES[(demo_n - 1) & 3][n]; }
                else if (b & BUTTON_START && !(f170b & 0x40)) { seul = TRUE; b_garde = b; }
                else touche = touches(j);
                if (!seul) cd_lance(FALSE);
            }
            cd_termine(n);
            if (fini) { if (suite()) n = 0; } else if (!etat.direct) { FIN_PARTIE }
            continue;
        }
        t0 = heure(); enc->nordre = 0; enc->defil = defilpx; jeu_image(); if (etat.saut) { etat.saut = 0; f170a |= 1; fin_boss(); } t1 = heure(); enc->logique = ecart(t1, t0); M(2)
        if (cad30 && image & 1) { if (image_passee(++n)) { if (suite()) n = 0; } else if (!etat.direct) { FIN_PARTIE } continue; }
        son_image(); jeu_anime(); if (bal_nc) envoi(bal_t[bal_page], (T_DECOR + BAL_N) << 5, bal_nc << 4); M(3) bool fini = textes_jeu(); M(4) u16 t2 = heure(); decor_suit(); boulettes_suit(); enc->decor = ecart(heure(), t2); M(5) for (u16 i = 0; i < nenv; i++) envoi(envois[i].src, envois[i].dst, envois[i].mots);
        M(6) pan_suit(); M(7) aff_ferme(); envoi(sat, 0xEC00, (nspr ? nspr : 1) << 2);
        enc->neto = neto; enc->corps = corps_pl ? corps_coul & 0x2000 ? 2 : 1 : 0; enc->corps_pos = corps_pos; enc->page = etopage; enc->images = ++n; enc->position = position; enc->score = jou.score; enc->alea = alea; enc->nspr = nspr; enc->perdus = aff_perdus; enc->manques = aff_manques; enc->affiche = ecart(heure(), t1);
        { u16 c = enc->logique + enc->affiche; if (cad30) c >>= 1; lourde = prets ? 0 : c > 340 ? 2 : c > 275 ? 1 : 0; etat.allege = eto_masque; }   // une trame : 262 lignes. Allege (regule, jeu.c) seulement si l'image d'avance est deja mangee : sinon une image longue ne se voit pas
        M(8) SYS_disableInts(); prets++; SYS_enableInts(); enc = enc == im ? im + 1 : im;
        while (prets > 1) ;                                                                     // l'autre tampon n'est pas encore parti
        if (fini) { if (suite()) n = 0; }
        else if (!etat.direct)
        {
            FIN_PARTIE
        }
    }
    return 0;
}
