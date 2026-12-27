// cd_image.h : une image jouee par le deuxieme processeur. cd_lance la demande, cd_recoit l'attend et reprend l'etat du jeu, cd_termine la prepare pour l'ecran pendant que la suivante se calcule.
static void cd_lance(bool seul)            // seul : rien n'est en cours, l'etat d'ici a pu changer (pause, CONTINUE, debut) : il part avec
{
    if (seul) mir_ecrit(&CDZ->m);
    suivant_passe = cad30 && image & 1; CD_LIBRE = seul; CD_TOUCHE = touche;
    cd_envoie(C_IMAGE, (seul ? F_ENTREE : 0) | (suivant_passe ? F_PASSE : 0) | (eteint() ? F_ETEINT : 0) | (prets ? F_AVANCE : 0) | (bal_pret ? F_BAL : 0)); cd_vol = TRUE;
}
static bool cd_recoit(void)
{
    if (!cd_attend(120)) return FALSE;
    const ZONE *z = CDZ; cd_vol = FALSE; cd_passe = suivant_passe; mir_lit(&z->m); cd_fin = z->fini != 0;
    for (u16 i = 0; i < z->nsons; i++) { u16 s = z->sons[i]; if (s >= 0x80 && s < 0x8000) zik((s16)(s - 0x100)); else son(s); }
    return TRUE;
}
static void cd_termine(u16 n)
{
    const ZONE *z = CDZ; const IMAGE *a = enc == im ? im + 1 : im; u16 t0 = heure(), nbal = 0, corps = 0, cpos = 0; enc->nordre = 0; enc->defil = cd_passe ? a->defil : z->defil; enc->logique = z->duree >> 1; aff_perdus = z->perdus; aff_manques = z->manques; etat.allege = z->allege;
    enc->texte = z->texte_env; if (enc->texte) COPIE4(texte, z->texte, 21 * 16)
    if (!cd_passe)
    {
        u16 k = z->tampon; sat = sats[k]; etopage = z->page; neto = z->neto; nspr = z->nspr; nenv = z->nenv; vol_n = z->vol_n; nbal = z->bal_nc; corps = z->corps; cpos = z->corps_pos;
        COPIE4(envois, z->env, nenv << 1) COPIE4(sat, z->sat, (nspr ? nspr : 1) << 1) COPIE4(etoc[etopage], z->etoc, neto) if (z->corps_neuf) COPIE4(corps_t, z->corps_t, 96)
        if (nbal) { COPIE4(bal_t[k], z->bal, nbal << 3) envoi(bal_t[k], (T_DECOR + BAL_N) << 5, nbal << 4); }
    }
    CD_LIBRE = 1;                                                                               // la banque peut partir
    son_image(); fondu_suit(); decor_suit();
    if (cd_passe) { enc->neto = a->neto; enc->corps = a->corps; enc->corps_pos = a->corps_pos; enc->page = a->page; pan_suit(); }
    else
    {
        boulettes_suit(); for (u16 i = 0; i < nenv; i++) envoi(SPR_TUILES + (u32)envois[i].src, envois[i].dst, envois[i].mots);
        pan_suit(); envoi(sat, 0xEC00, (nspr ? nspr : 1) << 2); enc->neto = neto; enc->corps = corps; enc->corps_pos = cpos; enc->page = etopage;
    }
    enc->decor = 0; enc->images = n; enc->position = position; enc->score = jou.score; enc->alea = alea; enc->nspr = nspr; enc->perdus = aff_perdus; enc->manques = aff_manques; enc->affiche = ecart(heure(), t0);
    SYS_disableInts(); prets++; SYS_enableInts(); enc = enc == im ? im + 1 : im;
    while (prets > 1) ;
}
