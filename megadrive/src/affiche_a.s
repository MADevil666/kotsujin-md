/* affiche_a.s : anime les objets et pose leurs vues dans la table des sprites (42C4 + 3FBC de l'original), puis les etoiles.
   Registres gardes d'un objet a l'autre : a4 = prochaine entree de la table, d7 = places restantes, a1 = temps (numero d'image),
   a5 = objet {x,y,angle,vue,sens,compteur}. OBJET recoit aussi a0 = IMG et d0 = palette ; il detruit d0-d6, a0, a2, a3. */
        .text
        .align  2
        .equ MAXCASB,120
        .equ MAXBAL,208                 /* boulettes : au-dela de MAXCASB, elles prennent la place d'etoiles */
        .equ MAXCOMP,48
        .equ MAXETO,144+MAXCASB                 /* comme affiche.h */
        .equ I_TYPE,12
        .equ I_PER,13
        .equ I_NV,14
        .equ I_AX,18
        .equ I_AY,20
        .equ I_BX,22
        .equ I_LX,24
        .equ I_BY,26
        .equ I_LY,28
        .equ I_VUES,30
        .equ I_FX,34
        .equ MAXEXP,8                   /* comme dans affiche.h */
        .equ I_GX,36
        .equ I_FY,38
        .equ I_GY,40
        .equ I_CX,42
        .equ I_CY,44
        .equ I_ANIM,46
        .equ I_CODE,50
        .equ I_TIC,54
        .equ I_TAILLE,58
        .macro  OUVRE                   /* debut d'une boucle */
        movea.l (satp_c).w,a4
        move.w  satfin+2,d7
        sub.w   a4,d7
        lsr.w   #3,d7
        movea.w (temps_c).w,a1
        .endm
        .macro  TICOBJ
#ifdef ESSAI
        movem.l d0-d6/a0-a4,-(sp)
        move.l  a5,-(sp)
        move.l  a0,-(sp)
        jsr     note
        addq.l  #8,sp
        movem.l (sp)+,d0-d6/a0-a4
#endif
        movea.l I_TIC(a0),a2
        jsr     (a2)
        .endm
        .macro  OBJET
#ifdef ESSAI
        movem.l d0-d6/a0-a4,-(sp)
        move.l  a5,-(sp)
        move.l  a0,-(sp)
        jsr     note
        addq.l  #8,sp
        movem.l (sp)+,d0-d6/a0-a4
#endif
        movea.l I_ANIM(a0),a2
        jsr     (a2)
        .endm

/* position, puis la routine de la vue d3 (vues_a.s) ; elle ne sert que si toutes les pieces de toutes les vues sont a l'ecran */
        .macro  POSE
        move.w  (a5),d1
        sub.w   I_CX(a0),d1
        asr.w   #6,d1
        cmp.w   I_GX(a0),d1
        bcc.s   99f                     /* relais : un saut court non pris coute 8 cycles au lieu de 12 */
        move.w  2(a5),d2
        sub.w   I_CY(a0),d2
        asr.w   #6,d2
        cmp.w   I_GY(a0),d2
        bcc.s   99f
        add.w   d3,d3                   /* les tables ont 18 vues, la derniere repetee */
        add.w   d3,d3
        movea.l I_CODE(a0),a2
        movea.l (a2,d3.w),a2
        jmp     (a2)
99:     jra     vbord
        .endm
        .macro  COMPTE fin              /* compteur + 4 (0E5E, toujours 4 ici) ; pas au bout : meme vue */
        moveq   #0,d3
        move.b  5(a5),d3
        move.b  7(a5),d4
        add.b   (aniv_c).w,d4
        move.b  d4,7(a5)
        sub.b   I_PER(a0),d4
        bcc.s   \fin
        POSE
        .endm
        .globl  anim_0,anim_2,anim_4,anim_6,anim_8,anim_10,anim_12,anim_14,anim_16,vlent
anim_2: COMPTE  1f
1:      move.b  d4,7(a5)
        addq.b  #1,d3
        cmp.b   I_NV(a0),d3
        bls.s   2f
        moveq   #0,d3
2:      move.b  d3,5(a5)
        POSE
anim_0: moveq   #0,d3
        move.b  5(a5),d3
        POSE
anim_8: COMPTE  1f
1:      move.b  d4,7(a5)
        addq.b  #1,d3
        cmp.b   I_NV(a0),d3
        bls.s   2f
        move.b  I_NV(a0),d3
2:      move.b  d3,5(a5)
        POSE
        .globl  anim_bout
/* bouts d'explosion (baku.004 et .005, sans contact) : certains, toujours les memes places, sont animes sans etre montres quand le calcul est trop long (regule) */
anim_bout: move.w a5,d3
        and.w   (bout_masque_c).w,d3
        jeq     anim_8
        jra     tic_8
/* explosions en cases du plan A (exp_prepare et exp_pose, jeu.c) : a5 est-il un des exp_n retenus ? Z = 1 : oui, seulement anime ici.
   Sinon il devient candidat pour l'image suivante s'il est immobile (code B0) ou si l'ecran est charge (exp_tout). a6 = occ de l'objet, a5 = enn. Garde a0, d0 */
exp_vu: lea     exp_l,a2
        move.w  exp_n,d3
        bra.s   2f
1:      cmpa.l  (a2),a5
        beq.s   9f
        addq.l  #8,a2
2:      dbra    d3,1b
        move.w  exp_c,d3
        cmpi.w  #MAXEXP,d3
        bcc.s   8f
        move.w  34(a5),d4               /* accroche ou a morceaux : non, et a6 ne serait pas son occ */
        andi.w  #0x126,d4
        bne.s   8f
        cmpa.l  #enn,a5
        bcs.s   8f
        cmpa.l  #enn+128*56,a5
        bcc.s   8f
        cmpi.b  #0xB0,27(a5)
        beq.s   3f
        tst.w   exp_tout
        beq.s   8f
3:      lsl.w   #3,d3
        lea     exp_l,a2
        adda.w  d3,a2
        move.l  a5,(a2)+
        move.l  a6,(a2)
        addq.w  #1,exp_c
8:      moveq   #1,d3
9:      rts
/* explosion abregee (exp_tri, jeu.c) : seulement animee. a6 = occ de l'objet, garde comme pour exp_vu */
exp_cache: move.l a6,d3
        subi.l  #occ,d3
        cmpi.l  #128,d3
        bcc.s   8f
        move.w  d3,d4
        lsr.w   #3,d4
        lea     exp_h,a2
        btst    d3,(a2,d4.w)            /* bit : modulo 8 */
        rts
8:      moveq   #0,d3                   /* Z : a montrer */
        rts
/* explosion montree : sa place dans exp_d ; d4 = 0x80 si elle est au plan A */
exp_plan: tst.w exp_dv
        jeq     tic_8
        move.w  #0x80,d4
        bsr.s   exp_note
        jra     tic_8
exp_pose8: tst.w exp_dv
        jeq     anim_8
        moveq   #0,d4
        bsr.s   exp_note
        jra     anim_8
exp_note: cmpa.l  #enn,a5
        bcs.s   9f
        move.l  a6,d3
        subi.l  #occ,d3
        cmpi.l  #128,d3
        bcc.s   9f
        or.w    d3,d4
        move.w  exp_dn,d3
        cmpi.w  #24,d3
        bcc.s   9f
        lea     exp_d,a2
        move.b  d4,(a2,d3.w)
        addq.w  #1,exp_dn
9:      rts
        .macro  EXPVU
        tst.w   exp_hn
        beq.s   2f
        bsr     exp_cache
        jne     tic_8
2:      tst.w   exp_ok
        beq.s   1f
        bsr     exp_vu
        jeq     exp_plan
1:
        .endm
        .globl  anim_gros,anim_moy,anim_moy2
anim_moy2: EXPVU
        jra     exp_pose8
/* explosions lancees en gerbe par un gros vaisseau (f1 = 2000 exactement) : deux places sur quatre, par paires car elles partent souvent en colonnes symetriques.
   L'explosion propre d'un ennemi est toujours montree. a6 = occ de l'objet : f1 = 2000 n'est jamais accroche ni a morceaux, donc toujours lu par EUNITE */
anim_moy: EXPVU
        cmpi.b #0xB0,27(a5)        /* baku.001 (un sprite) : celles de explo() restent, il y en a peu */
        jcc     exp_pose8
        jra     anim_gros2
anim_gros: EXPVU
anim_gros2: cmpi.w #0x2000,34(a5)
        jne     exp_pose8
        move.w  a6,d3
        and.w   (gros_masque_c).w,d3
        jeq     exp_pose8
        jra     tic_8
anim_4: COMPTE  1f
1:      move.b  d4,7(a5)
        add.b   6(a5),d3
        cmp.b   I_NV(a0),d3
        bls.s   2f
        neg.b   6(a5)
        add.b   6(a5),d3
2:      move.b  d3,5(a5)
        POSE
anim_10: move.b 4(a5),d4
        moveq   #0,d3
        tst.b   d4
        beq.s   1f
        cmpi.b  #64,d4
        beq.s   1f
        moveq   #2,d3
        cmpi.b  #64,d4
        bcs.s   1f
        moveq   #1,d3
1:      move.b  d3,5(a5)
        POSE
anim_12: moveq  #0,d3
        move.b  4(a5),d3
        addq.b  #8,d3
        lsr.b   #4,d3
        andi.w  #7,d3
        POSE
anim_14: moveq  #0,d3
        move.b  4(a5),d3
        addq.b  #2,d3
        lsr.b   #2,d3
        andi.w  #15,d3
        POSE
/* double laser du boss 3 (laser.002) : chaque segment est un ennemi ; ceux qui se suivent dans la table des sprites, de meme vue, a 16 points au plus du premier,
   font un seul sprite (images rayon.1 a .8, ecart de 2 a 16 points). ray_a = entree du premier segment du groupe, ray_s sa position, ray_o le dernier, ray_l l'ecart.
   Le premier segment est pose normalement ; ray_fin le remplace par l'image du groupe quand le groupe est fini (segment trop loin, ou ferme). */
/* SPR *vol_touche(premier, fin, table) : premier sprite qui couvre une case de la table (un mot long par rang, un bit par colonne), ou 0 */
        .globl  vol_touche
vol_touche: movem.l d2-d5/a2-a6,-(sp)
        movea.l 40(sp),a0
        movea.l 44(sp),a1
        movea.l 48(sp),a2
        lea     VOL_COL,a3
        lea     VOL_RANG,a4
        moveq   #0,d5                   /* colonnes prises dans un rang au moins */
        movea.l a2,a5
        .rept   25
        or.l    (a5)+,d5
        .endr
        beq.s   8f
1:      cmpa.l  a1,a0
        bcc.s   8f
        move.w  2(a0),d1                /* taille : largeur en bits 10-11, hauteur en 8-9 */
        move.w  d1,d3
        andi.w  #0xC00,d1
        add.w   6(a0),d1                /* x : 0 a 511 */
        addq.l  #8,a0
        add.w   d1,d1
        add.w   d1,d1                   /* la largeur passe en bits 12-13 : table de 4 x 1024, voir VOL_COL */
        move.l  (a3,d1.w),d4
        and.l   d5,d4
        beq.s   1b
        andi.w  #0x300,d3
        add.w   d3,d3
        add.w   -8(a0),d3
        add.w   d3,d3
        add.w   d3,d3
        movem.w (a4,d3.w),d0/d2         /* rangs - 1, premier x 4 */
        tst.w   d0
        bmi.s   1b
        lea     (a2,d2.w),a5
6:      move.l  (a5)+,d2
        and.l   d4,d2
        bne.s   7f
        dbra    d0,6b
        bra.s   1b
7:      subq.l  #8,a0
        move.l  a0,d0
        bra.s   9f
8:      moveq   #0,d0
9:      movem.l (sp)+,d2-d5/a2-a6
        rts
/* U16 vol_boucle(n) : garde les pieces encore la, a l'ecran et calees sur un decalage prevu ; case, jeu de cases, vol_t ; rangees par adresse d'ennemi decroissante. Rend leur nombre */
        .globl  vol_boucle,vol_pose
        .equ I_NUM,16
        .macro  VRANG perdue            /* a0 = rang de VOL_R, a5 = ennemi -> a1 jeu de cases, d1 premier rang, d3 rang suivant le dernier, d6 cases */
        move.w  2(a5),d1
        sub.w   (a0)+,d1
        asr.w   #6,d1
        moveq   #7,d2
        and.w   d1,d2
        add.w   d2,d2
        move.w  (a0,d2.w),d2
        jeq     \perdue
        lea     VOL_V,a1
        adda.w  d2,a1
        asr.w   #3,d1
        cmpi.w  #24,d1
        jgt     \perdue
        move.w  d1,d3
        add.w   6(a1),d3
        jle     \perdue
        move.w  18(a1),d2               /* cases en tout (deb[5]) */
        add.w   d6,d2
        cmpi.w  #190,d2
        jhi     \perdue
        move.w  d2,d6
        .endm
vol_boucle: movem.l d2-d7/a2-a6,-(sp)
        move.l  48(sp),d7
        subq.w  #1,d7
        move.l  52(sp),d5               /* celles qui etaient deja au plan, en tete et rangees */
        lea     vol_l,a2
        movea.l a2,a3                   /* ou ranger la suivante */
        moveq   #0,d6                   /* cases */
        lea     BIT,a6
#ifdef SUB
1:      moveq   #0,d0
#else
1:      moveq   #-1,d0                  /* enn est sous FF8000 : pas d'extension de signe */
#endif
        move.w  2(a2),d0
        movea.l d0,a0
        cmpi.b  #0xFF,(a0)
        jeq     9f
        move.w  (a2),d0
        movea.l d0,a5
        subq.w  #1,d5
        jmi     2f
        move.w  14(a5),d1
        cmp.w   14(a2),d1
        jne     2f
        move.w  (a5),d1
        cmp.w   16(a2),d1
        jne     2f
        lea     VOL_R,a0                /* elle n'a fait que descendre */
        adda.w  18(a2),a0
        VRANG   9f
        movea.l a3,a4
        cmpa.l  a2,a3
        beq.s   5f
        move.l  (a2)+,(a4)+             /* une place s'est liberee avant elle */
        move.l  (a2)+,(a4)+
        move.l  (a2)+,(a4)+
        move.l  (a2)+,(a4)+
        move.l  (a2)+,(a4)+
        lea     -20(a2),a2
        movea.l a3,a4
5:      moveq   #62,d0                  /* colonne x 2 */
        and.w   10(a4),d0
6:      move.l  a1,4(a4)
        move.w  d1,d2
        lsl.w   #6,d2
        addi.w  #0x4000,d2
        add.w   d0,d2
        swap    d2
        clr.w   d2
        move.l  d2,10(a4)               /* d, pos */
        move.w  #0x4000,8(a4)
        add.w   d0,d0                   /* masque */
        lea     (a6,d0.w),a0
        move.w  4(a1),d2
        add.w   d2,d2
        add.w   d2,d2
        move.l  (a0,d2.w),d0
        sub.l   (a0),d0
        tst.w   d1
        bpl.s   7f
        moveq   #0,d1
7:      cmpi.w  #25,d3
        bls.s   8f
        moveq   #25,d3
8:      sub.w   d1,d3
        subq.w  #1,d3
        add.w   d1,d1
        add.w   d1,d1
        lea     vol_t,a0
        adda.w  d1,a0
3:      or.l    d0,(a0)+
        dbra    d3,3b
        lea     20(a3),a3
9:      lea     20(a2),a2
        dbra    d7,1b
        move.w  d6,vol_nc
        move.l  a3,d0
        subi.l  #vol_l,d0
        divu.w  #20,d0
        movem.l (sp)+,d2-d7/a2-a6
        rts
2:      move.w  34(a5),d0               /* nouvelle, ou changee */
        andi.w  #0x126,d0
        jne     9b
        move.w  14(a5),d0
        andi.w  #0xFFFE,d0
        add.w   d0,d0
        lea     (pat_c).w,a0
        movea.l (a0,d0.w),a0
        move.w  I_NUM(a0),d0
        add.w   d0,d0
        lea     VOL_IDX,a0
        move.w  (a0,d0.w),d0
        jeq     9b
        lea     VOL_I,a0
        adda.w  d0,a0
        move.w  (a0),d0
        cmp.w   vol_bloc,d0             /* tuiles pas encore logees : a l'image suivante */
        beq.s   4f
        move.w  d0,vol_bloc
        jra     9b
4:      move.w  (a5),d4
        sub.w   2(a0),d4
        asr.w   #6,d4
        moveq   #7,d3
        and.w   d4,d3
        btst    #0,d3
        jne     9b
        move.w  4(a0,d3.w),d0
        jeq     9b
        move.w  d0,-(sp)
        lea     VOL_R,a0
        adda.w  d0,a0
        VRANG   vrej
        asr.w   #3,d4
        jmi     vrej2
        move.w  d4,d0
        add.w   4(a1),d0
        cmpi.w  #28,d0
        jhi     vrej2
        add.w   d4,d4
        move.w  2(a2),-(sp)             /* o */
        move.w  (a2),d2                 /* e */
        movea.l a3,a4
4:      cmpa.l  #vol_l,a4
        beq.s   5f
        cmp.w   -20(a4),d2
        bls.s   5f
        move.l  -(a4),20(a4)
        move.l  -(a4),20(a4)
        move.l  -(a4),20(a4)
        move.l  -(a4),20(a4)
        move.l  -(a4),20(a4)
        bra.s   4b
5:      move.w  d2,(a4)
        move.w  (sp)+,2(a4)
        move.w  14(a5),14(a4)
        move.w  (a5),16(a4)
        move.w  (sp)+,18(a4)
        move.w  d4,d0
        jra     6b
vrej2:  sub.w   18(a1),d6
vrej:   addq.l  #2,sp
        jra     9b
/* CASE *vol_pose(o) : cases de toutes les pieces, rangs -1 et 25 exclus */
vol_pose: movem.l d2-d5/a2-a3,-(sp)
        movea.l 28(sp),a0
        lea     vol_l,a2
        move.w  vol_n,d5
        subq.w  #1,d5
1:      movea.l 4(a2),a3
        move.l  8(a2),d2                /* coul, d */
        swap    d2
        add.w   vol_tu,d2               /* d, coul + tuile */
        move.w  10(a2),d0
        subi.w  #0x4000,d0
        asr.w   #6,d0
        movea.l (a3),a1
        move.w  18(a3),d3               /* cases */
        move.w  d0,d1
        add.w   6(a3),d1
        cmpi.w  #25,d1
        bls.s   2f                      /* bas a l'ecran ? */
        subi.w  #25,d1
        neg.w   d1
        add.w   6(a3),d1
        add.w   d1,d1
        move.w  8(a3,d1.w),d3
2:      tst.w   d0
        bpl.s   3f
        neg.w   d0
        add.w   d0,d0
        move.w  8(a3,d0.w),d0
        sub.w   d0,d3
        add.w   d0,d0
        add.w   d0,d0
        adda.w  d0,a1
3:      moveq   #7,d4
        and.w   d3,d4
        lsr.w   #3,d3
        bra.s   5f
4:      .rept   8
        move.l  (a1)+,d0
        add.l   d2,d0
        move.l  d0,(a0)+
        .endr
5:      dbra    d3,4b
        bra.s   7f
6:      move.l  (a1)+,d0
        add.l   d2,d0
        move.l  d0,(a0)+
7:      dbra    d4,6b
        lea     20(a2),a2
        dbra    d5,1b
        move.l  a0,d0
        movem.l (sp)+,d2-d5/a2-a3
        rts
        .globl  anim_volet
        .equ MAXVOL,18                  /* comme dans jeu.c ; VOLP : 20 octets */
anim_volet: movea.l vol_p,a2            /* volets : au plan A (vol_prepare), seulement la couleur et le rang dans la table des sprites. La suivante de la liste, presque toujours */
        move.w  a5,d4
        cmp.w   (a2),d4
        beq.s   4f
        move.w  2(a5),d3                /* encore hors de l'ecran : rien */
        sub.w   I_AY(a0),d3
        addi.w  #15*64,d3
        cmpi.w  #215*64,d3
        jcc     anim_0
        move.w  vol_n,d3
        beq.s   5f
        lea     vol_l,a2
1:      cmp.w   (a2),d4
        beq.s   4f
        lea     20(a2),a2
        subq.w  #1,d3
        bne.s   1b
5:      tst.w   vol_on
        jeq     anim_0
        cmpa.l  #enn,a5
        jcs     anim_0
        cmpa.l  #enn+128*56,a5
        jcc     anim_0
        move.w  vol_c,d3
        cmpi.w  #MAXVOL,d3
        jcc     anim_0
        addq.w  #1,vol_c
        add.w   d3,d3
        add.w   d3,d3
        move.w  d3,d4
        add.w   d3,d3
        add.w   d3,d3
        add.w   d4,d3                   /* x 20 */
        lea     vol_l,a2
        adda.w  d3,a2
        move.w  a5,(a2)+
        move.w  a6,(a2)
        jra     anim_0
4:      move.w  d0,8(a2)
        move.w  a4,12(a2)
        lea     20(a2),a2
        move.l  a2,vol_p
        rts
/* elements de decor qui sont des ennemis pour le jeu (tunnel et blocs du niveau 5, poutrelles, immeubles...) : ecran charge, gardes pour apres les tirs, qui passeraient sinon derriere (fond_pose, jeu.c).
   fond_p : place libre suivante (ennemi, couleur, x, y ; 8 octets), 0 : ordre normal ; un zero marque la fin du tableau */
        .globl  anim_fond
anim_fond: move.l fond_p,d3
        jeq     anim_0
        cmpa.l  #enn,a5                 /* un morceau d'ennemi compose n'est pas un ENN */
        jcs     anim_0
        cmpa.l  #enn+128*56,a5
        jcc     anim_0
        btst    #5,E_F1(a5)             /* 2000 : intouchable */
        jeq     anim_0
        movea.l d3,a2
        tst.w   (a2)                    /* tableau plein */
        jeq     anim_0
        move.w  2(a5),d4                /* hors de l'ecran en hauteur : rien a garder */
        sub.w   I_AY(a0),d4
        cmpi.w  #200*64,d4
        jge     anim_0
        move.w  a5,(a2)+
        move.w  d0,(a2)+
        move.l  (a5),(a2)+
        move.l  a2,fond_p
        rts
        .globl  anim_corps
anim_corps: cmpa.l corps_pl,a5          /* au plan dans cette image : seulement la couleur (touche) */
        bne.s   1f
        move.w  d0,corps_coul
        move.l  a4,corps_s              /* les sprites deja poses passent devant, les suivants derriere */
        rts
1:      cmpa.l  #enn,a5
        bcs.s   2f
        move.l  a5,corps_e
2:      jra     anim_0
        .globl  anim_ray
anim_ray: moveq #0,d3
        move.b  4(a5),d3
        addq.b  #2,d3
        lsr.b   #2,d3
        andi.w  #15,d3
        tst.w   ray_on
        jeq     rpose
        move.l  ray_a,d4
        beq.s   3f
        addq.l  #8,d4
        cmp.l   a4,d4                   /* autre chose pose depuis : l'ordre des sprites doit rester */
        bne.s   2f
        cmp.w   ray_v,d3
        bne.s   2f
        cmp.w   ray_c,d0
        bne.s   2f
        move.w  (a5),d1
        sub.w   ray_s,d1
        bpl.s   1f
        neg.w   d1
1:      move.w  2(a5),d2
        sub.w   ray_s+2,d2
        bpl.s   1f
        neg.w   d2
1:      cmp.w   d1,d2
        bls.s   1f
        move.w  d2,d1
1:      cmpi.w  #16*64+63,d1
        bhi.s   2f
        move.w  d1,ray_l
        move.l  (a5),ray_o
        rts
2:      bsr     ray_fin
3:      move.w  d3,ray_v
        move.w  d0,ray_c
        move.l  a4,-(sp)
        bsr     rpose
        move.l  (sp)+,d4
        cmp.l   a4,d4
        beq.s   1f                      /* hors de l'ecran, ou plus de place */
        move.l  d4,ray_a
        move.l  (a5),ray_s
        clr.w   ray_l
1:      rts
rpose:  POSE
/* garde tout sauf d4 */
ray_fin: move.w ray_l,d4
        addi.w  #64,d4
        lsr.w   #7,d4
        beq.s   1f
        movem.l d0-d3/d5-d7/a0/a2-a5,-(sp)
        mulu.w  #I_TAILLE,d4
        movea.l RAY_IM,a0
        lea     -I_TAILLE(a0,d4.w),a0
        lea     ray_o,a5
        move.w  ray_s,d1                /* milieu du premier et du dernier */
        ext.l   d1
        move.w  (a5),d2
        ext.l   d2
        add.l   d2,d1
        asr.l   #1,d1
        move.w  d1,(a5)
        move.w  ray_s+2,d1
        ext.l   d1
        move.w  2(a5),d2
        ext.l   d2
        add.l   d2,d1
        asr.l   #1,d1
        move.w  d1,2(a5)
        movea.l ray_a,a4
        moveq   #1,d7
        moveq   #0,d3
        move.w  ray_v,d3
        move.w  ray_c,d0
        bsr     vbord                   /* image absente de la memoire video : le premier segment reste */
        movem.l (sp)+,d0-d3/d5-d7/a0/a2-a5
1:      clr.l   ray_a
        rts
anim_16: moveq  #0,d3
        move.b  4(a5),d3
        addq.b  #4,d3
        lsr.b   #3,d3
        andi.w  #7,d3
        POSE
anim_6: moveq   #0,d3
        move.b  4(a5),d3
        addq.b  #3,d3
        lsr.b   #3,d3
        andi.w  #15,d3
        POSE

/* animation seule : la table des sprites est pleine */
        .globl  tic_0,tic_2,tic_4,tic_8,tic_10
        .macro  TIC suite
        move.b  7(a5),d4
        add.b   (aniv_c).w,d4
        move.b  d4,7(a5)
        sub.b   I_PER(a0),d4
        bcs.s   tic_0
        move.b  d4,7(a5)
        move.b  5(a5),d3
        .endm
tic_2:  TIC
        addq.b  #1,d3
        cmp.b   I_NV(a0),d3
        bls.s   1f
        moveq   #0,d3
1:      move.b  d3,5(a5)
tic_0:  rts
tic_8:  TIC
        addq.b  #1,d3
        cmp.b   I_NV(a0),d3
        bls.s   1f
        move.b  I_NV(a0),d3
1:      move.b  d3,5(a5)
        rts
tic_4:  TIC
        add.b   6(a5),d3
        cmp.b   I_NV(a0),d3
        bls.s   1f
        neg.b   6(a5)
        add.b   6(a5),d3
1:      move.b  d3,5(a5)
        rts
tic_10: moveq   #0,d3
        move.b  4(a5),d4
        beq.s   1f
        cmpi.b  #64,d4
        beq.s   1f
        moveq   #2,d3
        bcs.s   1f
        moveq   #1,d3
1:      move.b  d3,5(a5)
        rts

/* cas general. vlent : table presque pleine ou vue absente de la memoire video (d3 = vue x 4) ; vbord : bord de l'ecran (d3 = vue) */
vlent:  sub.w   I_FX(a0),d1
        sub.w   I_FY(a0),d2
        lsr.w   #2,d3
        moveq   #0,d5
        jra     vgen
vbord:  move.w  (a5),d1
        sub.w   I_AX(a0),d1
        asr.w   #6,d1
        move.w  2(a5),d2
        sub.w   I_AY(a0),d2
        asr.w   #6,d2
        move.w  d1,d4                   /* touche un bord ? */
        add.w   I_BX(a0),d4
        cmp.w   I_LX(a0),d4
        jcc     vfin
        move.w  d2,d4
        add.w   I_BY(a0),d4
        cmp.w   I_LY(a0),d4
        jcc     vfin
        moveq   #1,d5                   /* d5 : verifier les bords */
vgen:
vvue:  cmp.b  I_NV(a0),d3
        bls.s   vnv
        move.b  I_NV(a0),d3
vnv:  lsl.w   #3,d3
        movea.l I_VUES(a0),a2
        adda.w  d3,a2
        movea.l (a2)+,a3                /* pieces */
        move.w  (a2)+,d3                /* bloc x 4 */
        move.w  (a2),d6                 /* nombre */
        jeq     vfin
        cmp.w   d6,d7
        jcs     vpeu
vbloc: lea    bl,a2
        adda.w  d3,a2
        move.w  (a2)+,d4
        jeq     vmanque
        move.w  a1,(a2)                 /* a servi dans cette image */
vpret: add.w  d4,d0
        subq.w  #1,d6
        tst.b   d5
        jne     vboucle
        sub.w   d6,d7
        subq.w  #1,d7
vdedans: move.w (a3)+,d3              /* rien a verifier */
        add.w   d2,d3
        move.w  d3,(a4)+
        move.b  4(a3),(a4)+             /* taille ; l'octet suivant (chaine) est pose une fois pour toutes */
        addq.l  #1,a4
        move.w  (a3)+,d3
        add.w   d0,d3
        move.w  d3,(a4)+
        move.w  (a3)+,d3
        add.w   d1,d3
        move.w  d3,(a4)+
        addq.l  #2,a3
        dbra    d6,vdedans
        jra     vfin
vpeu: moveq  #1,d5                   /* la table ne suffira peut-etre pas ; pleine : rien a preparer */
        tst.w   d7
        jne     vbloc
        add.w   d6,(aff_perdus_c).w
        jra     vfin
vmanque: bsr   manque
        jne     vpret
        jra     vfin
vboucle: move.w (a3)+,d3              /* y */
        add.w   d2,d3
        move.w  d3,(a4)
        subi.w  #97+12,d3               /* l'image commence a la ligne 12 */
        cmpi.w  #231,d3
        bcc.s   vsaute6
        move.w  (a3)+,d3                /* tuile */
        add.w   d0,d3
        move.w  d3,4(a4)
        move.w  (a3)+,d3                /* x */
        add.w   d1,d3
        move.w  d3,6(a4)
        subi.w  #97,d3
        cmpi.w  #255,d3
        bcc.s   vsaute2
        tst.w   d7
        beq.s   vplein
        subq.w  #1,d7
        move.b  (a3),2(a4)
        addq.l  #2,a3
        addq.l  #8,a4
        dbra    d6,vboucle
        bra.s   vfin
vsaute6: addq.l #4,a3
vsaute2: addq.l #2,a3
        dbra    d6,vboucle
        bra.s   vfin
vplein: addq.w #1,d6
        add.w   d6,(aff_perdus_c).w
vfin: rts

/* la vue n'est pas en memoire video : d3 = bloc x 4 -> d4 = tuile, Z si pas de place */
manque: movem.l d0-d3/a0-a1,-(sp)
        moveq   #0,d4
        move.w  d3,d4
        lsr.w   #2,d4
        move.l  d4,-(sp)
        jsr     loge
        addq.l  #4,sp
        move.w  d0,d4
        movem.l (sp)+,d0-d3/a0-a1
        tst.w   d4
        bne.s   1f
        addq.w  #1,(aff_manques_c).w
        moveq   #0,d4
1:      rts

/* un seul objet, depuis le C : a0 = IMG, a1 = objet, d0 = palette ; detruit d1-d6, a2-a4 */
        .globl  objet_a
objet_a:
        move.l  a5,-(sp)
        move.w  d7,-(sp)
        movea.l a1,a5
        OUVRE
        OBJET
        move.l  a4,(satp_c).w
        move.w  (sp)+,d7
        movea.l (sp)+,a5
        rts

/* ---- tirs du joueur, du dernier au premier ; les places libres (image -1) sont sautees par quatre */
        .globl  anime_tirs
anime_tirs:
        movem.l d2-d7/a2-a6,-(sp)
        OUVRE
        lea     tir,a6
        .set    k,25
        .rept   26
        move.w  64*k+14(a6),d0
        and.w   64*k+30(a6),d0
        and.w   64*k+46(a6),d0
        and.w   64*k+62(a6),d0
        bmi.s   77f
        lea     64*k+48(a6),a5
        bsr.w   tquatre
77:
        .set    k,k-1
        .endr
        jra     ferme
tquatre:
        move.w  14(a5),d1
        jmi     1f
        cmpi.w  #0x40,d1                /* fumee : anime_fumees */
        jeq     1f
        andi.w  #0xFFFE,d1
        add.w   d1,d1
        lea     IMT,a0
        movea.l (a0,d1.w),a0
        move.w  #0x4000,d0
        OBJET
1:      lea     -16(a5),a5
        move.w  14(a5),d1
        jmi     1f
        cmpi.w  #0x40,d1                /* fumee : anime_fumees */
        jeq     1f
        andi.w  #0xFFFE,d1
        add.w   d1,d1
        lea     IMT,a0
        movea.l (a0,d1.w),a0
        move.w  #0x4000,d0
        OBJET
1:      lea     -16(a5),a5
        move.w  14(a5),d1
        jmi     1f
        cmpi.w  #0x40,d1                /* fumee : anime_fumees */
        jeq     1f
        andi.w  #0xFFFE,d1
        add.w   d1,d1
        lea     IMT,a0
        movea.l (a0,d1.w),a0
        move.w  #0x4000,d0
        OBJET
1:      lea     -16(a5),a5
        move.w  14(a5),d1
        jmi     1f
        cmpi.w  #0x40,d1                /* fumee : anime_fumees */
        jeq     1f
        andi.w  #0xFFFE,d1
        add.w   d1,d1
        lea     IMT,a0
        movea.l (a0,d1.w),a0
        move.w  #0x4000,d0
        OBJET
1:      rts
ferme:  tst.l   ray_a
        beq.s   1f
        bsr     ray_fin
1:      move.l  a4,(satp_c).w
        movem.l (sp)+,d2-d7/a2-a6
        rts

/* ---- fumees des missiles (tirs 35 a 64, image 0x40) : immobiles, posees en cases du plan A apres les etoiles, a 4 points pres */
        .macro  FUM t,f,b=-1                 /* une fumee ; t, f : decalages dans les tirs et dans fum_place */
        cmp.w   \t+14(a5),d6
        jne     79f
#ifdef ESSAI
        movem.l d0-d6/a0-a4,-(sp)
        pea     \t(a5)
        move.l  IMT+0x20*4,-(sp)
        jsr     note
        addq.l  #8,sp
        movem.l (sp)+,d0-d6/a0-a4
#endif
        moveq   #0,d3                   /* animation (tic_8) */
        move.b  \t+5(a5),d3
        move.b  \t+7(a5),d0
        add.b   (aniv_c).w,d0
        cmp.b   d4,d0
        bcs.s   73f
        sub.b   d4,d0
        cmp.w   a1,d3
        bcc.s   73f
        addq.w  #1,d3
        move.b  d3,\t+5(a5)
73:     move.b  d0,\t+7(a5)
        .if     \b>=0                   /* version allegee : places cachees, animees quand meme */
        btst    #\b,d7
        jne     79f
        .endif
        move.l  \t(a5),d0
        cmp.l   \f(a0),d0
        beq.s   74f
        lea     \f(a0),a2
        bsr     fplace
74:     move.w  \f+4(a0),d2
        jmi     79f                     /* hors de l'ecran */
        cmpa.l  a4,a3
        jhi     79f
        lsl.w   #6,d3
        add.w   \f+6(a0),d3
        lea     (a6,d3.w),a2
        .rept   4
        move.w  (a2)+,d0
        jmi     79f
        add.w   d5,d0
        move.w  (a2)+,d1
        add.w   d2,d1
        move.w  d1,(a3)+
        move.w  d0,(a3)+
        .endr
79:
        .endm
        .globl  anime_fumees
anime_fumees:
        movem.l d2-d7/a2-a6,-(sp)
        lea     tir+35*16,a5
        lea     FUMEE,a6
        bsr     fin_cases
        move.l  etocp,d0
        addi.l  #(MAXETO-4)*4,d0
        movea.l d0,a4
        movea.l IMT+0x20*4,a0
        moveq   #0,d4
        move.b  I_PER(a0),d4
        moveq   #0,d0
        move.b  I_NV(a0),d0
        movea.w d0,a1
        lea     fum_place,a0
        move.w  (fum_tuile_c).w,d5
        moveq   #0x40,d6
        move.w  (fum_masque_c).w,d7
        jne     5f
        .set    k,0
        .rept   30
        FUM     16*k,8*k
        .set    k,k+1
        .endr
        jra     6f
5:
        .set    k,0
        .rept   30
        FUM     16*k,8*k,(k&3)
        .set    k,k+1
        .endr
6:
        bsr     compte_cases
        movem.l (sp)+,d2-d7/a2-a6
        rts
/* nouvelle place : case du plan A et rang (y&4, x&4) dans FUMEE, a 4 points pres ; d0 = x,y ; a2 = place */
fplace: move.l  d0,(a2)
        move.w  #0xFFFF,4(a2)
        move.l  a4,-(sp)
        movea.l IMT+0x20*4,a4
        move.w  d0,d2
        swap    d0
        sub.w   I_AX(a4),d0
        sub.w   I_AY(a4),d2
        movea.l (sp)+,a4
        addi.w  #128,d0
        cmpi.w  #54*256,d0
        jcc     9f
        addi.w  #128,d2
        cmpi.w  #48*256,d2
        jcc     9f
        lsr.w   #3,d2                   /* rangee x 64, et y&4 en bit 5 */
        move.w  d2,d1
        andi.w  #0xFFC0,d2
        andi.w  #32,d1
        lsr.w   #8,d0
        bclr    #0,d0
        beq.s   8f
        addi.w  #16,d1
8:      add.w   d0,d2
        addi.w  #0x4000,d2
        move.w  d2,4(a2)
        move.w  d1,6(a2)
9:      rts
/* ---- segments de laser : anime_segs(IMG, premier, nombre) */
        .globl  anime_segs
anime_segs:
        movem.l d2-d7/a2-a6,-(sp)
        OUVRE
        movea.l 52(sp),a5
        movea.w 58(sp),a6
snext:  movea.l 48(sp),a0
        move.w  #0x4000,d0
        OBJET
        addq.l  #8,a5
        subq.w  #1,a6
        move.w  a6,d1
        jne     snext
        jra     ferme

/* ---- lasers bleus : un segment pose exactement sur le suivant est inutile ; deux segments voisins presque alignes font un seul sprite (images paire.*), poses avant les autres.
   Pile : 8 doubles, 8 seuls, puis premier segment du laser, fins des deux listes, image double, image simple */
        .globl  anime_lasers
        .equ AL_S,128
        .equ AL_Q,132
        .equ AL_Z,136
        .equ AL_P,140
        .equ AL_M,144
        .equ AL_N,148
anime_lasers:
        movem.l d2-d7/a2-a6,-(sp)
        lea     -AL_N(sp),sp
        OUVRE
        lea     las,a6
        move.l  #lseg,AL_S(sp)
1:      tst.w   12(a6)
        jmi     8f
        move.w  14(a6),d6
        jeq     8f
        moveq   #0,d0
        move.w  16(a6),d0
        lsr.w   #2,d0
        move.w  d0,d1
        mulu.w  #I_TAILLE,d1
        add.l   PAIRE_IM,d1
        move.l  d1,AL_P(sp)
        add.w   d0,d0
        add.w   d0,d0
        lea     IMT,a0
        move.l  (a0,d0.w),AL_M(sp)
        movea.l AL_S(sp),a5
        movea.l sp,a2
        lea     64(sp),a3
2:      cmpi.w  #1,d6
        jeq     4f
        move.w  (a5),d0
        move.w  2(a5),d1
        move.w  8(a5),d2
        sub.w   d0,d2
        move.w  10(a5),d3
        sub.w   d1,d3
        move.w  d2,d4
        or.w    d3,d4
        jeq     5f
        move.b  12(a5),d4
        sub.b   4(a5),d4
        addq.b  #4,d4
        andi.w  #0x7F,d4
        cmpi.w  #8,d4
        jhi     4f
        movea.w d3,a0
        move.w  d2,d5
        bpl.s   3f
        neg.w   d5
3:      tst.w   d3
        bpl.s   3f
        neg.w   d3
3:      cmp.w   d3,d5
        bcc.s   3f
        move.w  d3,d5
3:      cmpi.w  #7*64,d5
        jcs     4f
        cmpi.w  #15*64,d5
        jhi     4f
#ifdef ESSAI
        movem.l d0-d1/a0-a1,-(sp)
        pea     (a5)
        move.l  AL_M+20(sp),-(sp)
        jsr     note
        addq.l  #8,sp
        movem.l (sp)+,d0-d1/a0-a1
#endif
#ifdef ESSAI
        movem.l d0-d1/a0-a1,-(sp)
        pea     8(a5)
        move.l  AL_M+20(sp),-(sp)
        jsr     note
        addq.l  #8,sp
        movem.l (sp)+,d0-d1/a0-a1
#endif
        asr.w   #1,d2                   /* deux en un : au milieu */
        add.w   d0,d2
        move.w  d2,(a2)+
        move.w  a0,d3
        asr.w   #1,d3
        add.w   d1,d3
        move.w  d3,(a2)+
        lsr.w   #1,d4
        subq.b  #2,d4
        add.b   4(a5),d4
        andi.b  #0x7F,d4
        move.b  d4,(a2)+
        clr.b   (a2)+
        move.w  #0x100,(a2)+
        lea     16(a5),a5
        subq.w  #2,d6
        jne     2b
        bra.s   6f
4:      move.l  (a5)+,(a3)+
        move.l  (a5)+,(a3)+
        subq.w  #1,d6
        jne     2b
        bra.s   6f
5:
#ifdef ESSAI
        movem.l d0-d1/a0-a1,-(sp)
        pea     (a5)
        move.l  AL_M+20(sp),-(sp)
        jsr     note
        addq.l  #8,sp
        movem.l (sp)+,d0-d1/a0-a1
#endif
        addq.l  #8,a5
        subq.w  #1,d6
        jne     2b
6:      move.l  a2,AL_Q(sp)
        move.l  a3,AL_Z(sp)
        movea.l sp,a5
7:      cmpa.l  AL_Q(sp),a5
        jcc     7f
        movea.l AL_P(sp),a0
        move.w  #0x4000,d0
        OBJET
        addq.l  #8,a5
        jra     7b
7:      lea     64(sp),a5
7:      cmpa.l  AL_Z(sp),a5
        jcc     8f
        movea.l AL_M(sp),a0
        move.w  #0x4000,d0
        OBJET
        addq.l  #8,a5
        jra     7b
8:      lea     18(a6),a6
        addi.l  #64,AL_S(sp)
        cmpa.l  #las+90,a6
        jne     1b
        lea     AL_N(sp),sp
        jra     ferme

/* U16 anime_suite(image, segment, liste, n, couleur, xm, xl, ym, yl) : voir jeu.c. (sp) : numero d'image, deux octets */
        .globl  anime_suite
        .equ A_G,54                     /* 44 registres, 2 numero, retour, image */
anime_suite:
        movem.l d2-d7/a2-a6,-(sp)
        OUVRE
        movea.l 48(sp),a0
        movea.l 52(sp),a5
        movea.l 56(sp),a6
        move.b  -(a6),d1
        move.b  -(a6),d0
        subq.l  #2,sp
        move.b  d0,(sp)
        move.b  d1,1(sp)
        cmpi.l  #anim_ray,I_ANIM(a0)
        jne     sgautre
1:      subq.l  #8,a5
        move.w  (a5),d1
        sub.w   A_G+18(sp),d1
        cmp.w   A_G+22(sp),d1
        jcc     5f
        move.w  2(a5),d1
        sub.w   A_G+26(sp),d1
        cmp.w   A_G+30(sp),d1
        jcc     5f
        movea.l A_G-4(sp),a0
        move.w  A_G+14(sp),d0
        OBJET
2:      subq.w  #1,A_G+10(sp)
        jeq     sgfin
        move.b  -(a6),d1
        cmp.b   1(sp),d1
        jne     sgfin
        move.b  -(a6),d1
        cmp.b   (sp),d1
        beq.s   1b
        jra     sgfin
5:
#ifdef ESSAI
        move.l  a1,-(sp)
        move.l  a5,-(sp)
        move.l  A_G+4(sp),-(sp)
        jsr     note
        addq.l  #8,sp
        movea.l (sp)+,a1
#endif
        jra     2b
sgautre:
1:      subq.l  #8,a5
        movea.l A_G-4(sp),a0
        move.w  A_G+14(sp),d0
        OBJET
2:      subq.w  #1,A_G+10(sp)
        jeq     sgfin
        move.b  -(a6),d1
        cmp.b   1(sp),d1
        jne     sgfin
        move.b  -(a6),d1
        cmp.b   (sp),d1
        beq.s   1b
        jra     sgfin
sgfin:  move.l  a4,(satp_c).w
        move.l  A_G(sp),d0              /* nombre : (premier - dernier) / 8 */
        sub.l   a5,d0
        lsr.w   #3,d0
        addq.l  #2,sp
        movem.l (sp)+,d2-d7/a2-a6
        rts

/* ---- tirs ennemis : anime_balles(premiere, table des images) ; type en 12, suivante en 14 */
        .globl  anime_balles
anime_balles:
        movem.l d2-d7/a2-a6,-(sp)
        OUVRE
        movea.l 48(sp),a5
        movea.l 52(sp),a6
        tst.b   bal_plan
        jne     bplan
bnext:  move.w  12(a5),d1
        add.w   d1,d1
        movea.l (a6,d1.w),a0
        move.w  #0x4000,d0
        OBJET
        move.l  14(a5),d1
        movea.l d1,a5
        jne     bnext
        jra     ferme

/* pendant les boss, les boulettes rondes (type 0) sont des cases prioritaires du plan A, donc devant tout, comme dans l'original. La premiere de la liste est
   dessus : une case deja prise recoit une tuile composee. Au bord, ou s'il n'y a plus de place : un sprite. grille (texte, vide pendant le jeu) : 32x25 octets,
   numero de la case dans la page + 1. a6 grille, a3 page, a2 BALC, a1 origines, d6 nombre de cases, d5 bal_tuile */
        .macro  BCASE dec               /* une des quatre cases ; d0 = place dans la grille, a0 = entree de BALC */
        move.w  (a0)+,d4
        beq.s   3f
        moveq   #0,d1
        move.b  \dec(a6,d0.w),d1
        bne.s   2f
        addq.w  #1,d6
        move.b  d6,\dec(a6,d0.w)
        move.w  d0,d1
        add.w   d1,d1
        addi.w  #0x4000+\dec*2,d1
        move.w  d1,(a3)+
        add.w   d5,d4
        move.w  d4,(a3)+
        move.w  (a0)+,(a1)+
        bra.s   4f
2:      bmi.s   1f                      /* bit 7 : case deja composee */
        ori.b   #0x80,\dec(a6,d0.w)
        jsr     bprem
        bra.s   4f
1:      jsr     bcompose
        bra.s   4f
3:      addq.l  #2,a0
4:
        .endm
        .macro  BREGS
        lea     BALC,a2
        movea.l texte,a6
        move.w  bal_tuile,d5
        .endm
bplan:  move.w  bal_page,d1
        add.w   d1,d1
        add.w   d1,d1
        lea     bal_t,a3
        move.l  (a3,d1.w),bal_tp
        moveq   #0,d6
        movea.l etocp,a3
        BREGS
        lea     800(a6),a1              /* origine de chaque case, derriere la grille : 208 mots */
        tst.w   vol_n                   /* deux boucles : sans volet ni corps de boss au plan, rien a verifier */
        jne     bplv
        cmpi.w  #0x4000,corps_bx
        jne     bplv
        jra     bpln
        .macro  BBOUCLE s,o
bpl\s:    move.w  12(a5),d1
        jne     bautre\s
#ifdef ESSAI
        movem.l d0-d6/a0-a4,-(sp)
        move.l  a5,-(sp)
        pea     IM
        jsr     note
        addq.l  #8,sp
        movem.l (sp)+,d0-d6/a0-a4
#endif
        moveq   #0,d3                   /* animation (anim_2 : 4 vues, periode 8) */
        move.b  5(a5),d3
        move.b  7(a5),d4
        add.b   (aniv_c).w,d4
        move.b  d4,7(a5)
        subq.b  #8,d4
        bcs.s   1f
        move.b  d4,7(a5)
        addq.b  #1,d3
        andi.b  #3,d3
        move.b  d3,5(a5)
1:      move.w  (a5),d1
        subi.w  #224,d1
        asr.w   #6,d1
        cmpi.w  #216,d1
        jhi     bbordx\s
        move.w  2(a5),d2
        subi.w  #224,d2
        asr.w   #6,d2
        cmpi.w  #192,d2
        jhi     bbord\s
        cmp.w   bal_max,d6
        jhi     bbord\s
        .if     \o
        tst.w   vol_n                   /* sur un volet pose au plan : un sprite */
        beq.s   2f
        move.w  d2,d4
        lsr.w   #3,d4
        add.w   d4,d4
        add.w   d4,d4
        lea     vol_t,a0
        move.l  (a0,d4.w),d0
        or.l    4(a0,d4.w),d0
        move.w  d1,d4
        lsr.w   #3,d4
        lsr.l   d4,d0
        andi.w  #3,d0
        jne     bbord\s
2:
        move.w  d1,d4                   /* sur le corps du boss pose au plan : un sprite */
        sub.w   corps_bx,d4
        cmp.w   corps_bl,d4
        bcc.s   1f
        move.w  d2,d4
        sub.w   corps_by,d4
        cmp.w   corps_bh,d4
        jcs     bbord\s
1:
        .endif
        moveq   #0,d0
        move.w  d2,d0                   /* place dans la grille : y/8*32 + x/8 */
        andi.w  #0xF8,d0
        add.w   d0,d0
        add.w   d0,d0
        move.w  d1,d4
        lsr.w   #3,d4
        add.w   d4,d0
        cmpi.w  #MAXCOMP-4,bal_nc
        jhi     bplein\s
bok\s:    andi.w  #7,d2
        lsl.w   #3,d2
        andi.w  #7,d1
        or.w    d1,d2
        lsl.w   #6,d3
        or.w    d3,d2
        lsl.w   #4,d2
        lea     (a2,d2.w),a0
        BCASE   0
        BCASE   1
        BCASE   32
        BCASE   33
bpls\s:   move.l  14(a5),d1
        movea.l d1,a5
        jne     bpl\s
        move.w  d6,(neto_c).w
        jeq     ferme
        move.l  a4,-(sp)
        jsr     bfait
        movea.l (sp)+,a4
        lea     1216(a6),a0             /* la grille et les origines redeviennent vides (texte : 1344 octets) */
        moveq   #0,d0
        moveq   #0,d1
        moveq   #0,d2
        moveq   #0,d3
        moveq   #0,d4
        moveq   #0,d5
        movea.l d0,a1
        movea.l d0,a2
        moveq   #37,d6
1:      movem.l d0-d5/a1-a2,-(a0)
        dbra    d6,1b
        jra     ferme
bplein\s: move.b  (a6,d0.w),d4            /* plus de tuile a composer : seulement si les quatre cases sont libres */
        or.b    1(a6,d0.w),d4
        or.b    32(a6,d0.w),d4
        or.b    33(a6,d0.w),d4
        jeq     bok\s
bbordx\s: move.w  2(a5),d2
        subi.w  #224,d2
        asr.w   #6,d2
bbord\s:  addi.w  #31,d1                  /* en sprite, deja animee : cas courant (dans l'ecran, tuile prete, table pas pleine), comme cv0 a cv3 */
        cmpi.w  #252,d1
        bcc.s   bbordl\s
        addi.w  #31,d2
        cmpi.w  #231,d2
        bcc.s   bbordl\s
        tst.w   d7
        beq.s   bbordl\s
        move.w  d3,d0
        add.w   d0,d0
        add.w   d0,d0
        lea     (bl_c).w,a0
        adda.w  d0,a0
        move.w  (a0)+,d4
        beq.s   bbordl\s
        move.w  (temps_c).w,(a0)
        subq.w  #1,d7
        addi.w  #109,d2
        move.w  d2,(a4)+
        clr.b   (a4)
        addq.l  #2,a4
        addi.w  #0x4000,d4
        move.w  d4,(a4)+
        addi.w  #97,d1
        move.w  d1,(a4)+
        jra     bpls\s
bbordl\s: movem.l d6/a1/a3,-(sp)          /* en sprite, deja animee */
        lea     IM,a0
        movea.w (temps_c).w,a1
        move.w  #0x4000,d0
        jsr     bpose
        jra     bret\s
bautre\s: movem.l d6/a1/a3,-(sp)
        add.w   d1,d1
        movea.l 52+12(sp),a6
        movea.l (a6,d1.w),a0
        movea.w (temps_c).w,a1
        move.w  #0x4000,d0
        OBJET
bret\s:   movem.l (sp)+,d6/a1/a3
        BREGS
        jra     bpls\s
        .endm
        BBOUCLE n,0
        BBOUCLE v,1
bpose:  POSE

/* boulette dans une case deja prise (d1 = numero + 1, bit 7 si elle est composee) : tuile a composer ; (a0)+ = place dans BAL_POINTS. Les couches sont seulement notees, dans la place de la
   tuile elle-meme (bal_tp) : rang du prochain mot, puis place de chaque couche, la premiere au-dessus ; bfait compose a la fin. L'origine de la case devient le rang de la tuile x 32.
   Au-dela de 15 couches, celles du dessous sont oubliees. Perdent d1-d4 */
bprem:  move.w  (a0)+,d4
        add.w   d1,d1
        lea     798(a6),a2
        adda.w  d1,a2                   /* origine de la case */
        move.w  (a2),d3
        swap    d3
        move.w  d4,d3                   /* l'ancienne, la nouvelle */
        move.w  bal_nc,d2
        addq.w  #1,bal_nc
        move.w  d2,d4
        lsl.w   #5,d4
        move.w  d4,(a2)
        add.w   bal_comp,d2
        movea.l etocp,a2
        add.w   d1,d1
        adda.w  d1,a2
        move.w  d2,-2(a2)               /* la case */
        movea.l bal_tp,a2
        adda.w  d4,a2
        move.w  #6,(a2)+
        move.l  d3,(a2)
        lea     BALC,a2
        rts
bcompose:
        move.w  (a0)+,d4
        add.b   d1,d1                   /* le bit 7 s'en va */
        lea     798(a6),a2
        adda.w  d1,a2
        move.w  (a2),d2
        movea.l bal_tp,a2
        adda.w  d2,a2
        move.w  (a2),d2
        cmp.w   -2(a2,d2.w),d4          /* exactement sur la precedente */
        beq.s   1f
        cmpi.w  #32,d2
        bcc.s   1f
        addq.w  #2,(a2)
        move.w  d4,(a2,d2.w)
1:      lea     BALC,a2
        rts
/* compose toutes les tuiles notees, du dessous vers le dessus : huit lignes dans huit registres. a6 : la grille */
bfait:  move.w  bal_nc,d1
        jeq     9f
        movea.l bal_tp,a0
        lsl.w   #5,d1
        lea     (a0,d1.w),a5
        lea     BAL_COUCHES,a3
1:      movea.w (a0),a2
        adda.l  a0,a2
        lea     2(a0),a4
        moveq   #0,d0
        move.w  -(a2),d0                /* celle du dessous : entiere */
        lsl.l   #3,d0
        lea     BAL_POINTS+32,a1
        adda.l  d0,a1
        movem.l (a1),d0-d7
2:      movea.w -(a2),a1                /* les suivantes : leurs lignes non vides seulement (bal_couches.inc) */
        adda.l  a3,a1
        movem.l (a1),a1/a6
        jmp     (a6)
        .globl  bfa,bfb
bfa:    .irp    r,d0,d1,d2,d3,d4,d5,d6,d7
        and.l   (a1)+,\r
        or.l    28(a1),\r
        .endr
        cmpa.l  a4,a2
        jne     2b
        jra     3f
bfb:    .irp    r,d7,d6,d5,d4,d3,d2,d1,d0
        and.l   -(a1),\r
        or.l    32(a1),\r
        .endr
        cmpa.l  a4,a2
        jne     2b
3:      movem.l d0-d7,(a0)
        lea     32(a0),a0
        cmpa.l  a5,a0
        bne     1b
        movea.l texte,a6
9:      rts

/* ---- eclairs : anime_eclairs(premier, table des images) ; type en 4, suivant en 8 */
        .globl  anime_eclairs
anime_eclairs:
        movem.l d2-d7/a2-a6,-(sp)
        OUVRE
        movea.l 48(sp),a5
        movea.l 52(sp),a6
lnext:  moveq   #15,d1
        and.b   4(a5),d1
        add.w   d1,d1
        add.w   d1,d1
        movea.l (a6,d1.w),a0
        move.w  a5,d0                   /* impacts (types 0 a 4) : meme regle que les bouts d'explosion */
        and.w   (ecl_masque_c).w,d0
        beq.s   1f
        cmpi.w  #5*4,d1
        jcs     lcache
1:      tst.w   ecl_max                 /* au plus ecl_max impacts par bande de 8 lignes : les plus recents, en tete de liste */
        beq.s   3f
        cmpi.w  #5*4,d1
        bcc.s   3f
        move.w  2(a5),d2
        sub.w   I_AY(a0),d2
        asr.w   #8,d2
        asr.w   #1,d2                   /* (y - ay) >> 6 >> 3 : bande, de -1 a 25 */
        addq.w  #1,d2
        cmpi.w  #26,d2
        jhi     lcache
        movea.l ecl_b,a2
        adda.w  d2,a2
        move.w  ecl_max,d2
        cmp.b   (a2),d2
        jls     lcache
        cmp.b   1(a2),d2
        jls     lcache
        addq.b  #1,(a2)+
        addq.b  #1,(a2)
3:      move.w  #0x4000,d0
        OBJET
lsuit:  move.l  8(a5),d1
        movea.l d1,a5
        jne     lnext
        jra     ferme
lcache: TICOBJ
        jra     lsuit

/* ---- debris : anime_debris(premier, table des images, arret) -> dernier ; image en 12, suivant en 16 ; plein_d : le premier apres lequel la table est pleine */
        .globl  anime_debris
anime_debris:
        movem.l d2-d7/a2-a6,-(sp)
        OUVRE
        movea.l 48(sp),a5
        movea.l 52(sp),a6
dnext:  move.w  a5,d1                   /* debris caches par regule() : animes seulement */
        and.w   (deb_masque_c).w,d1
        jne     dcache
        move.w  12(a5),d1
        add.w   d1,d1
        add.w   d1,d1
        movea.l (a6,d1.w),a0
        move.w  #0x4000,d0
        OBJET
        tst.w   d7
        jeq     dplein
1:
dsuit:  move.l  a5,d0
        move.l  16(a5),d1
        movea.l d1,a5
        cmp.l   56(sp),d1
        jne     dnext
        jra     ferme
dcache: move.w  12(a5),d1
        add.w   d1,d1
        add.w   d1,d1
        movea.l (a6,d1.w),a0
        TICOBJ
        jra     dsuit
dplein: tst.l   (plein_d_c).w
        jne   2f
        move.l  a5,(plein_d_c).w
2:      move.w  (aff_perdus_c).w,d1           /* un debris visible a deja manque : les suivants sont seulement animes */
        cmp.w   (perdus0_c).w,d1
        jeq     1b
3:      move.l  a5,d0
        move.l  16(a5),d1
        movea.l d1,a5
        cmp.l   56(sp),d1
        jeq     ferme
        move.w  12(a5),d1
        add.w   d1,d1
        add.w   d1,d1
        movea.l (a6,d1.w),a0
        TICOBJ
        jra     3b

/* ---- ennemis, du dernier au premier : anime_ennemis(haut, bas), groupes de quatre places ; plein_g : le premier groupe apres lequel la table est pleine */
        .equ E_IMG,14
        .equ E_TOUCHE,26
        .equ E_F1,34
        .equ E_PARENT,38
        .equ E_ID,46
        .globl  anime_ennemis
anime_ennemis:
        movem.l d2-d7/a2-a6,-(sp)
        OUVRE
        move.l  48(sp),d0
        addq.w  #1,d0
        lsl.w   #2,d0
        lea     occ,a6
        adda.w  d0,a6
        mulu.w  #56,d0
        lea     enn,a5
        adda.l  d0,a5
        tst.w   d7
        jeq     egroupe                 /* deja pleine : groupe par groupe */
evite:  move.l  a6,d1                   /* groupes vides sautes d'un coup */
        subi.l  #occ,d1
        lsr.w   #2,d1
evite2: sub.w   54(sp),d1               /* d1 = groupe qui vient d'etre fait */
        jeq     ferme
        subq.w  #1,d1
        moveq   #-1,d0
1:      cmp.l   -(a6),d0
        dbne    d1,1b
        jeq     ferme
        move.l  a6,d0
        subi.l  #occ,d0
        lea     egroupes(pc),a0
        movea.l (a0,d0.w),a5
        addq.l  #4,a6
        jra     eun
egroupes:
        .set    k,1
        .rept   32
        .long   enn+224*k
        .set    k,k+1
        .endr
egroupe:
        moveq   #-1,d0
        cmp.l   -(a6),d0
        jne   evu
        lea     -224(a5),a5
etour:  move.l  a6,d1
        subi.l  #occ,d1
        lsr.w   #2,d1                   /* groupe qui vient d'etre fait */
        tst.w   d7
        jne   1f
        tst.b   (plein_g_c).w
        jpl   1f
        move.b  d1,(plein_g_c).w
1:      cmp.w   54(sp),d1
        jeq     ferme
        tst.w   d7
        jne     evite2
        move.w  (aff_perdus_c).w,d2
        cmp.w   (perdus0_c).w,d2
        jeq     egroupe
/* table pleine et un ennemi visible a deja manque : les suivants sont seulement animes ; d1 = groupe qui vient d'etre fait */
fgroupes: sub.w 54(sp),d1
        jeq     ferme
        subq.w  #1,d1
        moveq   #-1,d0
1:      cmp.l   -(a6),d0
        dbne    d1,1b
        jeq     ferme
        move.l  a6,d0
        subi.l  #occ,d0
        lea     egroupes(pc),a0
        movea.l (a0,d0.w),a5
        addq.l  #4,a6
fun:    lea     -56(a5),a5
        cmpi.b  #0xFF,-(a6)
        jeq     fsuiv
        move.w  E_F1(a5),d1
        tst.b   d1
        jpl   1f
        btst    #0,E_TOUCHE(a5)
        jeq   1f
        ori.b   #2,E_TOUCHE(a5)
        andi.b  #0xFE,E_TOUCHE(a5)
        jra   3f
1:      andi.b  #0xFD,E_TOUCHE(a5)
3:      andi.w  #0x126,d1
        jeq     ftic
        andi.w  #0x26,d1
        jne     fcomp
        movea.l a5,a2                   /* accroche : rien si un parent a disparu */
#ifdef ESSAI
        movem.w (a5),d1-d2
#endif
        move.w  E_ID(a5),d3
4:      movea.l E_PARENT(a2),a2
        cmp.w   E_ID(a2),d3
        jne     fsuiv
        #ifdef ESSAI
        add.w   (a2),d1                 /* le journal des essais note la position absolue */
        add.w   2(a2),d2
#endif
        btst    #0,E_F1(a2)
        jne   4b
#ifdef ESSAI
        move.l  (a5),-(sp)
        move.w  d1,(a5)
        move.w  d2,2(a5)
        move.w  E_IMG(a5),d1
        andi.w  #0xFFFE,d1
        add.w   d1,d1
        lea     (pat_c).w,a0
        movea.l (a0,d1.w),a0
        TICOBJ
        move.l  (sp)+,(a5)
        jra     fsuiv
#endif
ftic:   move.w  E_IMG(a5),d1
        andi.w  #0xFFFE,d1
        add.w   d1,d1
        lea     (pat_c).w,a0
        movea.l (a0,d1.w),a0
        TICOBJ
fsuiv:  move.w  a6,d1
        andi.w  #3,d1
        jne     fun
        move.l  a6,d1
        subi.l  #occ,d1
        lsr.w   #2,d1
        jra     fgroupes
fcomp:  move.l  a4,(satp_c).w                 /* objet a morceaux : en C ; la couleur n'importe plus */
        move.l  #0x4000,-(sp)
        move.l  a5,-(sp)
        jsr     anime_compose
        addq.l  #8,sp
        OUVRE
        jra     fsuiv
evu:    addq.l  #4,a6
        .macro  EUNITE l,suite          /* une place du groupe ; les quatre sont deroulees */
\l:     lea     -56(a5),a5
        cmpi.b  #0xFF,-(a6)
        jeq     \suite
        move.w  E_F1(a5),d1
        move.w  #0x4000,d0
        tst.b   d1
        bpl.s   1f
        btst    #0,E_TOUCHE(a5)
        beq.s   1f
        ori.b   #2,E_TOUCHE(a5)
        andi.b  #0xFE,E_TOUCHE(a5)
        move.w  #0x6000,d0
        bra.s   3f
1:      andi.b  #0xFD,E_TOUCHE(a5)
3:      andi.w  #0x126,d1
        bne.s   98f
        move.w  E_IMG(a5),d1
        andi.w  #0xFFFE,d1
        add.w   d1,d1
        lea     (pat_c).w,a0
        movea.l (a0,d1.w),a0
        OBJET
        jra     \suite
98:     jra     ecomp
        .endm
        EUNITE  eun,eun2
        EUNITE  eun2,eun3
        EUNITE  eun3,eun4
        EUNITE  eun4,etour
        jra     etour
esuiv:  move.w  a6,d1                   /* retour des objets composes : place suivante du groupe (occ est aligne sur 4) */
        andi.w  #3,d1
        jeq     etour
        subq.w  #2,d1
        jeq     eun3
        jcs     eun4
        jra     eun2
ecomp:  andi.w  #0x26,d1
        jeq   eacc
        move.l  a4,(satp_c).w                 /* objet a morceaux : en C */
        moveq   #0,d1
        move.w  d0,d1
        move.l  d1,-(sp)
        move.l  a5,-(sp)
        jsr     anime_compose
        addq.l  #8,sp
        OUVRE
        jra     esuiv
eacc:   movea.l a5,a2                   /* accroche : position absolue le temps du dessin (1393) */
        move.w  E_ID(a5),d3
        movem.w (a5),d1-d2
        move.w  E_F1(a5),d4
4:      movea.l E_PARENT(a2),a2
        cmp.w   E_ID(a2),d3
        jne     esuiv
        add.w   (a2),d1
        add.w   2(a2),d2
        move.w  E_F1(a2),d4
        btst    #8,d4
        jne   4b
        move.l  (a5),-(sp)
        move.w  d1,(a5)
        move.w  d2,2(a5)
        move.w  E_IMG(a5),d1
        andi.w  #0xFFFE,d1
        add.w   d1,d1
        lea     (pat_c).w,a0
        movea.l (a0,d1.w),a0
        bsr   eobjet
        move.l  (sp)+,(a5)
        jra     esuiv
eobjet: OBJET
        rts

/* ---- etoiles : points du plan A ; celles que le decor opaque recouvre ne sont pas posees */
        .equ Z_IMG,10
        .equ Z_SUIV,14
        .equ Z_COL,20                   /* colonne du decor, en octets */
        .equ Z_CEL,22                   /* colonne du plan A x 2 ; negatif : au bord */
        .equ Z_RG,24                    /* (image x 64 + x&7) x 8 */
        .globl  anime_etoiles
anime_etoiles:
        movem.l d2-d7/a2-a6,-(sp)
        move.w  (defilpx_c).w,d7              /* adresses des 26 rangees visibles, refaites quand la rangee du bas change */
        move.w  d7,d0
        lsr.w   #3,d0
        cmp.w   rangee_vue,d0
        beq.s   2f
        move.w  d0,rangee_vue
        move.l  d0,-(sp)                /* seul le mot bas sert */
        jsr     rangees_refait
        addq.l  #4,sp
2:      andi.w  #7,d7
        lea     rangees,a6
        lea     IM+I_TAILLE*31,a0             /* IM_ETO0 : les cinq etoiles ont la meme taille */
        move.w  #0xFFF8,d5
        move.w  #12800,d6
        lea     ETO_Y,a1
        lea     ETOILE,a4
        movea.w (eto_tuile_c).w,a2
        bsr     fin_cases
        movea.l (etoact_c).w,a5
        jra  zsuite
zbouclem:                               /* boucle allegee : une etoile sur deux ou sur quatre */
        move.w  a5,d0
        and.w   (eto_masque_c).w,d0
        jne     zsautem
        move.w  2(a5),d0
        cmp.w   d6,d0                   /* 200 lignes */
        jcc     zsautem
        lsr.w   #2,d0
        and.w   d5,d0
        movem.w (a1,d0.w),d0-d2         /* ETO_Y : 199-ligne, case, rang */
        add.w   d7,d0
        lsr.w   #1,d0
        andi.w  #0xFC,d0
        movea.l (a6,d0.w),a0            /* rangee du decor */
        move.w  Z_COL(a5),d4            /* negatif : x a change, tout est a recalculer */
        jmi     zcalcm
zcolm:
        btst    #4,(a0,d4.w)
        jne     zsautem
        cmpa.l  eto_fin,a3              /* page pleine (beaucoup de boulettes) */
        jhi     zsautem
#ifdef ESSAI
        movem.l d0-d6/a0-a4,-(sp)
        move.w  2(a5),d0
        ext.l   d0
        move.w  (a5),d2
        ext.l   d2
        moveq   #0,d1
        move.w  Z_IMG(a5),d1
        move.l  d0,-(sp)
        move.l  d2,-(sp)
        move.l  d1,-(sp)
        jsr     note_etoile
        lea     12(sp),sp
        movem.l (sp)+,d0-d6/a0-a4
#endif
        move.w  Z_CEL(a5),d0
        jmi     zbordm
        tst.w   d2
        jmi     zbordm
        or.w    Z_RG(a5),d2             /* rang dans ETOILE : image, y&7, x&7 ; 8 octets chacun */
        lea     (a4,d2.w),a0
        add.w   d1,d0                   /* case : y/8*64 + x/8*2 */
        move.w  (a0)+,d3
        add.w   d0,d3
        move.w  d3,(a3)+
        move.w  (a0)+,d3
        add.w   a2,d3
        move.w  d3,(a3)+
        add.w   (a0)+,d0
        move.w  (a0),d3                 /* FFFF : pas de deuxieme case */
        bmi.s   zsautem
        move.w  d0,(a3)+
        add.w   a2,d3
        move.w  d3,(a3)+
zsautem: move.l  Z_SUIV(a5),d0
        movea.l d0,a5
        jne     zbouclem
        jra     zfin
zboucle:
        move.w  2(a5),d0
        cmp.w   d6,d0                   /* 200 lignes */
        jcc     zsaute
        lsr.w   #2,d0
        and.w   d5,d0
        movem.w (a1,d0.w),d0-d2         /* ETO_Y : 199-ligne, case, rang */
        add.w   d7,d0
        lsr.w   #1,d0
        andi.w  #0xFC,d0
        movea.l (a6,d0.w),a0            /* rangee du decor */
        move.w  Z_COL(a5),d4            /* negatif : x a change, tout est a recalculer */
        jmi     zcalc
zcol:
        btst    #4,(a0,d4.w)
        jne     zsaute
#ifdef ESSAI
        movem.l d0-d6/a0-a4,-(sp)
        move.w  2(a5),d0
        ext.l   d0
        move.w  (a5),d2
        ext.l   d2
        moveq   #0,d1
        move.w  Z_IMG(a5),d1
        move.l  d0,-(sp)
        move.l  d2,-(sp)
        move.l  d1,-(sp)
        jsr     note_etoile
        lea     12(sp),sp
        movem.l (sp)+,d0-d6/a0-a4
#endif
        move.w  Z_CEL(a5),d0
        jmi     zbord
        tst.w   d2
        jmi     zbord
        or.w    Z_RG(a5),d2             /* rang dans ETOILE : image, y&7, x&7 ; 8 octets chacun */
        lea     (a4,d2.w),a0
        add.w   d1,d0                   /* case : y/8*64 + x/8*2 */
        move.w  (a0)+,d3
        add.w   d0,d3
        move.w  d3,(a3)+
        move.w  (a0)+,d3
        add.w   a2,d3
        move.w  d3,(a3)+
        add.w   (a0)+,d0
        move.w  (a0),d3                 /* FFFF : pas de deuxieme case */
        bmi.s   zsaute
        move.w  d0,(a3)+
        add.w   a2,d3
        move.w  d3,(a3)+
zsaute: move.l  Z_SUIV(a5),d0
        movea.l d0,a5
        jne     zboucle
        jra     zfin
zbouclemb:                               /* boucle allegee : une etoile sur deux ou sur quatre */
        move.w  4(a5),d0                /* deplacement (etoiles_a) fait ici, en passant */
        add.w   2(a5),d0
        move.w  d0,2(a5)
        cmp.w   d6,d0                   /* 200 lignes */
        jcc     zhorsmb
        move.w  a5,d4
        and.w   (eto_masque_c).w,d4
        jne     zsautemb
        lsr.w   #2,d0
        and.w   d5,d0
        movem.w (a1,d0.w),d0-d2         /* ETO_Y : 199-ligne, case, rang */
        add.w   d7,d0
        lsr.w   #1,d0
        andi.w  #0xFC,d0
        movea.l (a6,d0.w),a0            /* rangee du decor */
        move.w  Z_COL(a5),d4            /* negatif : x a change, tout est a recalculer */
        jmi     zcalcmb
zcolmb:
        btst    #4,(a0,d4.w)
        jne     zsautemb
        cmpa.l  eto_fin,a3
        jhi     zsautemb
#ifdef ESSAI
        movem.l d0-d6/a0-a4,-(sp)
        move.w  2(a5),d0
        ext.l   d0
        move.w  (a5),d2
        ext.l   d2
        moveq   #0,d1
        move.w  Z_IMG(a5),d1
        move.l  d0,-(sp)
        move.l  d2,-(sp)
        move.l  d1,-(sp)
        jsr     note_etoile
        lea     12(sp),sp
        movem.l (sp)+,d0-d6/a0-a4
#endif
        move.w  Z_CEL(a5),d0
        jmi     zbordmb
        tst.w   d2
        jmi     zbordmb
        or.w    Z_RG(a5),d2             /* rang dans ETOILE : image, y&7, x&7 ; 8 octets chacun */
        lea     (a4,d2.w),a0
        add.w   d1,d0                   /* case : y/8*64 + x/8*2 */
        move.w  (a0)+,d3
        add.w   d0,d3
        move.w  d3,(a3)+
        move.w  (a0)+,d3
        add.w   a2,d3
        move.w  d3,(a3)+
        add.w   (a0)+,d0
        move.w  (a0),d3                 /* FFFF : pas de deuxieme case */
        bmi.s   zsautemb
        move.w  d0,(a3)+
        add.w   a2,d3
        move.w  d3,(a3)+
zsautemb: move.l  Z_SUIV(a5),d0
        movea.l d0,a5
        jne     zbouclemb
        jra     zfin
zhorsmb: tst.w  d0                      /* au-dessus de l'image : rien ; en dessous : rendue a la liste libre */
        jmi     zsautemb
        bsr     zrend
        jne     zbouclemb
        jra     zfin
zboucleb:
        move.w  4(a5),d0                /* deplacement (etoiles_a) fait ici, en passant */
        add.w   2(a5),d0
        move.w  d0,2(a5)
        cmp.w   d6,d0                   /* 200 lignes */
        jcc     zhorsb
        lsr.w   #2,d0
        and.w   d5,d0
        movem.w (a1,d0.w),d0-d2         /* ETO_Y : 199-ligne, case, rang */
        add.w   d7,d0
        lsr.w   #1,d0
        andi.w  #0xFC,d0
        movea.l (a6,d0.w),a0            /* rangee du decor */
        move.w  Z_COL(a5),d4            /* negatif : x a change, tout est a recalculer */
        jmi     zcalcb
zcolb:
        btst    #4,(a0,d4.w)
        jne     zsauteb
#ifdef ESSAI
        movem.l d0-d6/a0-a4,-(sp)
        move.w  2(a5),d0
        ext.l   d0
        move.w  (a5),d2
        ext.l   d2
        moveq   #0,d1
        move.w  Z_IMG(a5),d1
        move.l  d0,-(sp)
        move.l  d2,-(sp)
        move.l  d1,-(sp)
        jsr     note_etoile
        lea     12(sp),sp
        movem.l (sp)+,d0-d6/a0-a4
#endif
        move.w  Z_CEL(a5),d0
        jmi     zbordb
        tst.w   d2
        jmi     zbordb
        or.w    Z_RG(a5),d2             /* rang dans ETOILE : image, y&7, x&7 ; 8 octets chacun */
        lea     (a4,d2.w),a0
        add.w   d1,d0                   /* case : y/8*64 + x/8*2 */
        move.w  (a0)+,d3
        add.w   d0,d3
        move.w  d3,(a3)+
        move.w  (a0)+,d3
        add.w   a2,d3
        move.w  d3,(a3)+
        add.w   (a0)+,d0
        move.w  (a0),d3                 /* FFFF : pas de deuxieme case */
        bmi.s   zsauteb
        move.w  d0,(a3)+
        add.w   a2,d3
        move.w  d3,(a3)+
zsauteb: move.l  Z_SUIV(a5),d0
        movea.l d0,a5
        jne     zboucleb
        jra     zfin
zhorsb: tst.w  d0                      /* au-dessus de l'image : rien ; en dessous : rendue a la liste libre */
        jmi     zsauteb
        bsr     zrend
        jne     zboucleb
        jra     zfin
zrend:  lea     etoact,a0               /* retire a5 ; a5 = la suivante, Z si aucune */
1:      move.l  (a0),d0
        cmp.l   a5,d0
        beq.s   2f
        movea.l d0,a0
        lea     Z_SUIV(a0),a0
        jra     1b
2:      move.l  Z_SUIV(a5),d0
        move.l  d0,(a0)
        move.l  (etolib_c).w,Z_SUIV(a5)
        move.l  a5,(etolib_c).w
        movea.l d0,a5
        tst.l   d0
        rts
zsuite: move.l  a5,d0
        jeq     zfin
        tst.b   eto_du
        jeq     1f
        clr.b   eto_du
        tst.w   (eto_masque_c).w
        jne     zbouclemb
        jra     zboucleb
1:      tst.w   (eto_masque_c).w
        jne     zbouclem
        jra     zboucle
zfin:   bsr     compte_cases
        movem.l (sp)+,d2-d7/a2-a6
        rts
zcalc:  move.w  (a5),d3
        move.w  d0,-(sp)
        move.w  d3,d4
        asr.w   #8,d4
        andi.w  #0xFFFE,d4
        move.w  d4,Z_COL(a5)
        sub.w   IM+I_TAILLE*31+I_AX,d3
        asr.w   #6,d3
        moveq   #-1,d0
        cmpi.w  #221,d3
        bcc.s   1f
        moveq   #0,d0
        move.b  d3,d0
        andi.w  #0xF8,d0
        lsr.w   #2,d0
1:      move.w  d0,Z_CEL(a5)
        andi.w  #7,d3
        move.w  Z_IMG(a5),d0
        lsl.w   #6,d0
        or.w    d0,d3
        lsl.w   #3,d3
        move.w  d3,Z_RG(a5)
        move.w  (sp)+,d0
        jra     zcol
zbord:  bsr     compte_cases            /* au bord : version C */
        move.w  2(a5),d0
        ext.l   d0
        move.l  d0,-(sp)
        move.w  (a5),d0
        ext.l   d0
        move.l  d0,-(sp)
        moveq   #0,d0
        move.w  Z_IMG(a5),d0
        move.l  d0,-(sp)
        jsr     aff_etoile
        lea     12(sp),sp
        lea     ETO_Y,a1
        bsr     fin_cases
        jra   zsaute
zcalcm:  move.w  (a5),d3
        move.w  d0,-(sp)
        move.w  d3,d4
        asr.w   #8,d4
        andi.w  #0xFFFE,d4
        move.w  d4,Z_COL(a5)
        sub.w   IM+I_TAILLE*31+I_AX,d3
        asr.w   #6,d3
        moveq   #-1,d0
        cmpi.w  #221,d3
        bcc.s   1f
        moveq   #0,d0
        move.b  d3,d0
        andi.w  #0xF8,d0
        lsr.w   #2,d0
1:      move.w  d0,Z_CEL(a5)
        andi.w  #7,d3
        move.w  Z_IMG(a5),d0
        lsl.w   #6,d0
        or.w    d0,d3
        lsl.w   #3,d3
        move.w  d3,Z_RG(a5)
        move.w  (sp)+,d0
        jra     zcolm
zbordm:  bsr     compte_cases            /* au bord : version C */
        move.w  2(a5),d0
        ext.l   d0
        move.l  d0,-(sp)
        move.w  (a5),d0
        ext.l   d0
        move.l  d0,-(sp)
        moveq   #0,d0
        move.w  Z_IMG(a5),d0
        move.l  d0,-(sp)
        jsr     aff_etoile
        lea     12(sp),sp
        lea     ETO_Y,a1
        bsr     fin_cases
        jra   zsautem
zcalcb:  move.w  (a5),d3
        move.w  d0,-(sp)
        move.w  d3,d4
        asr.w   #8,d4
        andi.w  #0xFFFE,d4
        move.w  d4,Z_COL(a5)
        sub.w   IM+I_TAILLE*31+I_AX,d3
        asr.w   #6,d3
        moveq   #-1,d0
        cmpi.w  #221,d3
        bcc.s   1f
        moveq   #0,d0
        move.b  d3,d0
        andi.w  #0xF8,d0
        lsr.w   #2,d0
1:      move.w  d0,Z_CEL(a5)
        andi.w  #7,d3
        move.w  Z_IMG(a5),d0
        lsl.w   #6,d0
        or.w    d0,d3
        lsl.w   #3,d3
        move.w  d3,Z_RG(a5)
        move.w  (sp)+,d0
        jra     zcolb
zbordb:  bsr     compte_cases            /* au bord : version C */
        move.w  2(a5),d0
        ext.l   d0
        move.l  d0,-(sp)
        move.w  (a5),d0
        ext.l   d0
        move.l  d0,-(sp)
        moveq   #0,d0
        move.w  Z_IMG(a5),d0
        move.l  d0,-(sp)
        jsr     aff_etoile
        lea     12(sp),sp
        lea     ETO_Y,a1
        bsr     fin_cases
        jra   zsauteb
zcalcmb:  move.w  (a5),d3
        move.w  d0,-(sp)
        move.w  d3,d4
        asr.w   #8,d4
        andi.w  #0xFFFE,d4
        move.w  d4,Z_COL(a5)
        sub.w   IM+I_TAILLE*31+I_AX,d3
        asr.w   #6,d3
        moveq   #-1,d0
        cmpi.w  #221,d3
        bcc.s   1f
        moveq   #0,d0
        move.b  d3,d0
        andi.w  #0xF8,d0
        lsr.w   #2,d0
1:      move.w  d0,Z_CEL(a5)
        andi.w  #7,d3
        move.w  Z_IMG(a5),d0
        lsl.w   #6,d0
        or.w    d0,d3
        lsl.w   #3,d3
        move.w  d3,Z_RG(a5)
        move.w  (sp)+,d0
        jra     zcolmb
zbordmb:  bsr     compte_cases            /* au bord : version C */
        move.w  2(a5),d0
        ext.l   d0
        move.l  d0,-(sp)
        move.w  (a5),d0
        ext.l   d0
        move.l  d0,-(sp)
        moveq   #0,d0
        move.w  Z_IMG(a5),d0
        move.l  d0,-(sp)
        jsr     aff_etoile
        lea     12(sp),sp
        lea     ETO_Y,a1
        bsr     fin_cases
        jra   zsautemb
fin_cases:                              /* a3 = premiere case libre de la page */
        moveq   #0,d0
        move.w  (neto_c).w,d0
        add.w   d0,d0
        add.w   d0,d0
        movea.l etocp,a3
        adda.l  d0,a3
        rts
compte_cases:
        move.l  a3,d0
        sub.l   etocp,d0
        lsr.w   #2,d0
        move.w  d0,(neto_c).w
        rts

/* U16 cherche_place(U32 n,U32 d) : voir affiche.c */
        .globl  cherche_place
cherche_place:
        movem.l d2-d6/a2,-(sp)
        move.w  30(sp),d2               /* n */
        move.w  34(sp),d1               /* segment courant */
        lea     sv,a0
        lea     bl+2,a1
        move.w  (temps_c).w,d5
        moveq   #1,d6
zneuf:  move.w  d1,d0                   /* debut de la suite */
        beq.s   zf
        move.w  d2,d4
zseg:   move.w  4(a0,d1.w),d3
        bmi.s   zlibre
        move.w  (a1,d3.w),d3
        neg.w   d3
        add.w   d5,d3
        cmp.w   d6,d3
        bls.s   zpris
zlibre: sub.w   2(a0,d1.w),d4
        bls.s   zf                      /* assez de place */
        move.w  6(a0,d1.w),d1
        bne.s   zseg
        moveq   #0,d0
zf:     movem.l (sp)+,d2-d6/a2
        rts
zpris:  move.w  6(a0,d1.w),d1
        bra.s   zneuf

/* explosions cachees (exp_tri, jeu.c) */
        .globl  exp_vieux
exp_vieux:
        movem.l d2-d7/a2-a6,-(sp)
        movem.l 48(sp),d6-d7
        lea     exp_h,a0
        lea     enn,a2
        lea     occ,a3
        lea     pat,a4
        moveq   #0,d5
        moveq   #15,d4
1:      move.b  (a0),d0
        beq.s   8f
        moveq   #0,d3
        movea.l a2,a5
        movea.l a3,a6
2:      lsr.b   #1,d0
        bcc.s   4f
        cmpi.b  #-1,(a6)
        beq.s   3f
        move.w  14(a5),d1
        andi.w  #0xFFFE,d1
        add.w   d1,d1
        move.l  (a4,d1.w),d1
        cmp.l   d6,d1
        bcs.s   3f
        cmp.l   d7,d1
        bhi.s   3f
        moveq   #1,d5
        tst.b   5(a5)
        bne.s   4f
        tst.b   7(a5)
        bne.s   4f
3:      bclr    d3,(a0)
4:      lea     56(a5),a5
        addq.l  #1,a6
        addq.w  #1,d3
        tst.b   d0
        bne.s   2b
8:      addq.l  #1,a0
        lea     448(a2),a2
        addq.l  #8,a3
        dbra    d4,1b
        move.w  d5,d0
        movem.l (sp)+,d2-d7/a2-a6
        rts
