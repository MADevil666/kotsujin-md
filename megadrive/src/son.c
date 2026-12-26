// son.c : musique (paquet XGM2 fait par son/musique.py) et bruitages (son/bruits.py). Le pilote Z80 modifie joue un paquet de bruitage par battement de la musique, comme NAX sur le PC-98.
#include <genesis.h>
#include "jeu.h"
extern const u8 musiques[], fmVolTable[100], psgVolTable[100];
extern const U8 BRUITS[], BRUIT_PRIO[27]; extern const U16 BRUIT_DEB[27], BRUIT_DUREE[27];
static const u16 BATTEMENTS[15] = {719, 667, 800, 773, 773, 824, 925, 719, 746, 824, 925, 719, 438, 773, 746};      // en 1/100 ms (son/pistes.json)
#define FILE_Z80 ((vu8*)(Z80_RAM + 0x1D00))
static const U8 *volatile suite_b; static vu8 neuf; static u8 ecr;
static u16 morceau; static u16 baisse, bpas; static bool fond, sourd; static u8 dernier; static u16 quand;
// appelee a chaque balayage, Z80 deja arrete : garde quatre battements d'avance
void son_trame(void)
{
    const U8 *p = suite_b; if (!p) return;
    vu8 *z = FILE_Z80; u8 lu = z[0x80];
    if (neuf) { neuf = 0; ecr = lu; }                                                           // le nouveau bruitage remplace la fin de l'ancien
    while (((ecr - lu) & 0x7F) < 4 * 8)
    {
        u8 n = *p; if (n == 0xFF) { p = 0; break; }
        vu8 *d = z + ecr; for (n++; n; n--) *d++ = *p++;
        ecr = (ecr + 8) & 0x7F;
    }
    z[0x81] = ecr; suite_b = p;
}
static void coupe(void) { static const U8 RIEN[] = {2, 0xDF, 0xFF, 0xFF}; suite_b = 0; neuf = 1; suite_b = RIEN; }   // voie 3 et bruit muets, reste de l'ancien bruitage oublie
// B3BF : un bruitage a la fois ; le precedent n'est coupe avant sa fin que par une priorite au moins egale
static void bruitage(U16 n)
{
    if (!n || n > 26) return;
    if (dernier != 0xFF && (u16)(quand + BRUIT_DUREE[dernier]) >= image && BRUIT_PRIO[dernier] > BRUIT_PRIO[n]) return;
    dernier = n; quand = image; if (sourd) return;
    suite_b = 0; neuf = 1; suite_b = BRUITS + BRUIT_DEB[n];
}
static void volume(u16 tl)                 // fondu de NAX : tout baisse de 0,75 dB par pas
{
    u16 v = 100; while (v && fmVolTable[v - 1] <= tl) v--; if (v < 100 && !v) v = 1; XGM2_setFMVolume(v);
    u16 a = (tl * 3 + 4) >> 3; v = 100; while (v > 1 && psgVolTable[v - 1] <= a) v--; XGM2_setPSGVolume(v);
}
static u8 attend, delai;                   // morceau a lancer (+ 1), images a attendre
static void lance(u16 n) { attend = 0; XGM2_setFMVolume(100); XGM2_setPSGVolume(100); XGM2_playTrack(n); morceau = n; }
static void musique(S16 n)                 // B3A7 ; -1 : fondu (B3B9)
{
    if (n == -2) { fond = FALSE; attend = 0; suite_b = 0; XGM2_stop(); return; }                            // B3B3 : silence
    if (n < 0) { if (!fond) { fond = TRUE; baisse = 0; bpas = 0; } return; }
    if (n > 14) return;
    if (n == 11 || n == 12) { sourd = TRUE; coupe(); }                                                                 // bilan : FC37 = 1, plus de bruitages
    if (fond) { fond = FALSE; XGM2_stop(); attend = n + 1; delai = 3; return; }                 // pendant un fondu : couper d'abord. Le volume remis tout de suite reveillait les notes du PSG, bloquees 0,3 s jusqu'au morceau suivant (gresillement avant le jingle)
    lance(n);
}
void son_image(void)                       // une fois par image : fondu, 47 pas en 1251 battements (mesure)
{
    if (attend && !--delai) lance(attend - 1);
    if (!fond) return;
    bpas += 1772; u16 b = BATTEMENTS[morceau] * 26U; if (bpas < b) return;                       // 17,72 ms par image
    bpas -= b; if (++baisse >= 48) { XGM2_pause(); return; }      // comme NAX : apres le fondu, plus de bruitages jusqu'au morceau suivant
    volume(baisse);
}
void son_reprend(void) { fond = FALSE; baisse = 0; XGM2_setFMVolume(100); XGM2_setPSGVolume(100); XGM2_resume(); }   // AH=4 (CONTINUE, YES) : le morceau reprend ou il en etait, au volume normal
static const u8 NIV_ZIK[8] = {0, 1, 2, 3, 4, 5, 6, 14};                                         // 07CB
void son_niveau(U16 n) { coupe(); dernier = 0xFF; sourd = FALSE; musique(NIV_ZIK[n]); }
void son_init(void)
{
    XGM2_loadDriver(TRUE); XGM2_load(musiques); Z80_requestBus(TRUE); FILE_Z80[0x80] = FILE_Z80[0x81] = 0; Z80_releaseBus(); dernier = 0xFF; son = bruitage; zik = musique;
}
// test/son.sh : 0x100 + morceau, ou 0x200 + bruitage repete toutes les 2 s (0x3xx : fondu apres 5 s) ; ne rend pas la main
void son_essai(u16 v)
{
    XGM2_stop(); suite_b = 0; sourd = FALSE; waitMs(500); musique(v >> 8 == 2 ? 6 : v >> 8 >= 4 ? v & 15 : v & 255);
    for (u16 t = 0; ; t++)
    {
        waitMs(16); if ((v >> 8 == 3 || v >> 8 == 4 || v >> 8 == 6) && t == 300) musique(-1); if (v >> 8 >= 3) son_image();
        if (v >> 8 >= 4 && v >> 8 < 7 && t == 300 + (v >> 8 == 6 ? 48 : 16) * (v >> 4 & 15)) musique(11);                         // 0x4dm : morceau m, fondu, jingle 16 x d images apres ; 0x5dm : sans fondu
        if (v >> 8 == 7) { if (t == 300) bruitage(17); if (t == 300 + 4 * (v >> 4 & 15)) musique(11); }   // 0x7dm : morceau m, explosion du boss, jingle 4 x d images apres
        if (v >> 8 == 2 && !(t % 120)) { suite_b = 0; neuf = 1; suite_b = BRUITS + BRUIT_DEB[v & 255]; }
    }
}
