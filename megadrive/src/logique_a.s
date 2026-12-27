/* logique_a.s : boucles chaudes de la logique */
        .text
        .align  2
/* BTIR *cherche_tir(BTIR *a) : premier tir, a partir de a, dont la boite touche (tx,ty,tw,th) ; la derniere entree touche toujours */
        .globl  cherche_tir
cherche_tir:
        movea.l 4(sp),a0
        movem.l d2-d5,-(sp)
        move.w  (tx_c).w,d2
        move.w  d2,d3
        move.w  (tw_c).w,d0
        sub.w   d0,d2                   /* bords de l'ennemi : d2..d3, d4..d5 */
        add.w   d0,d3
        move.w  (ty_c).w,d4
        move.w  d4,d5
        move.w  (th_c).w,d0
        sub.w   d0,d4
        add.w   d0,d5
        moveq   #10,d0
        moveq   #8,d1
1:      cmp.w   (a0)+,d3
        blt.s   5f
        cmp.w   (a0)+,d2
        bgt.s   6f
        cmp.w   (a0)+,d5
        blt.s   7f
        cmp.w   (a0)+,d4
        bgt.s   8f
        subq.l  #8,a0
        move.l  a0,d0
        movem.l (sp)+,d2-d5
        rts
5:      adda.w  d0,a0
        cmp.w   (a0)+,d3
        bge.s   2f
        adda.w  d0,a0
        bra.s   1b
2:      cmp.w   (a0)+,d2
        ble.s   3f
6:      adda.w  d1,a0
        bra.s   1b
3:      cmp.w   (a0)+,d5
        bge.s   4f
7:      addq.l  #6,a0
        bra.s   1b
4:      cmp.w   (a0)+,d4
        ble.s   9f
8:      addq.l  #4,a0
        bra.s   1b
9:      subq.l  #8,a0
        move.l  a0,d0
        movem.l (sp)+,d2-d5
        rts

/* ---- void presents_a(void) : boucle des ennemis presents (voir ennemis(), version C dans les essais REFC) ----
   a2 = ennemi, a3 = occ apres le groupe, a4 = pat, a5 = cadres, a6 = jou, d7 = groupes restants - 1.
   Dans un ennemi : d2 = x, d3 = y, d4 = f1. Les routines C gardent d2-d7/a2-a6. */
        .equ E_X,0
        .equ E_Y,2
        .equ E_VX,8
        .equ E_VY,10
        .equ E_DEFIL,12
        .equ E_IMG,14
        .equ E_TOUCHE,26
        .equ E_OP,27
        .equ E_TEMPO,28
        .equ E_SCRIPT,30
        .equ E_F1,34
        .equ E_F2,36
        .equ E_TIRS,44
        .equ E_B1,54
        .equ E_PARENT,38
        .equ E_ID,46
        .equ J_INVINC,30
        .equ J_MORT,32
        .equ J_LAS,84                   /* las_refait, las_loin */
        .macro  LIT16 d                 /* mot a l'envers en (a0)+ -> \d ; detruit d1 */
        move.b  (a0)+,d1
        move.b  (a0)+,-(sp)
        move.w  (sp)+,\d
        move.b  d1,\d
        .endm
        .globl  presents_a
presents_a:
        movem.l d2-d7/a2-a6,-(sp)
        lea     occ,a3
        lea     (pat_c).w,a4
        lea     cadres,a5
        lea     jou,a6
        moveq   #31,d7                  /* 128 places, par quatre */
pg:     moveq   #-1,d0
1:      cmp.l   (a3)+,d0
        dbne    d7,1b
        jeq     pfin
        move.w  d7,d0                   /* premier ennemi du groupe */
        add.w   d0,d0
        add.w   d0,d0
        lea     pgroupes(pc),a0
        movea.l (a0,d0.w),a2
        cmpi.b  #0xFF,-4(a3)
        jeq     2f
        bsr     pun
2:      lea     56(a2),a2
        cmpi.b  #0xFF,-3(a3)
        jeq     3f
        bsr     pun
3:      lea     56(a2),a2
        cmpi.b  #0xFF,-2(a3)
        jeq     4f
        bsr     pun
4:      lea     56(a2),a2
        cmpi.b  #0xFF,-1(a3)
        jeq     5f
        bsr     pun
5:      dbra    d7,pg
pfin:   movem.l (sp)+,d2-d7/a2-a6
        rts
pgroupes:
        .set    k,31
        .rept   32
        .long   enn+224*k
        .set    k,k-1
        .endr

pdirige: ext.w  d5                      /* op < 0x80 : direction */
        move.l  d5,-(sp)
        move.l  a2,-(sp)
        jsr     dirige
        addq.l  #8,sp
        jra     pavance
pun:    moveq   #0,d5
        move.w  E_F1(a2),d4
        btst    #3,d4
        jeq     plit
        move.w  (defilpx_c).w,d0              /* pose sur le decor */
        move.w  d0,d1
        sub.w   E_DEFIL(a2),d1
        jeq     plit
        move.w  d0,E_DEFIL(a2)
        lsl.w   #6,d1
        add.w   d1,E_Y(a2)
plit:   move.b  E_OP(a2),d5
        move.w  E_TEMPO(a2),d0
        subq.w  #1,d0
        jeq     plu
        move.w  d5,d6                   /* d6 = vieux */
        move.w  d0,E_TEMPO(a2)
        jra     pop
/* instruction suivante ; a0 = script, pas encore range ; la duree vaut deja 1 */
plu:    movea.l E_SCRIPT(a2),a0
plu2:   move.w  d5,d6
        move.b  (a0)+,d5
        jpl     pr0
        cmpi.b  #0x93,d5
        jeq     pr93
        cmpi.b  #0x9D,d5
        jeq     pr9d
        cmpi.b  #0x82,d5
        jeq     pr82
        move.l  a0,E_SCRIPT(a2)
        move.b  d5,E_OP(a2)
        cmpi.b  #0x86,d5
        jeq     pavance
        cmpi.b  #0x80,d5
        jeq     pfixe
        jra     pop2
pr0:    move.l  a0,E_SCRIPT(a2)
        move.b  d5,E_OP(a2)
        jra     pdirige
pr9d:   subq.b  #1,E_B1(a2)             /* boucle */
        jeq     1f
        LIT16   d0
        lea     -2(a0,d0.w),a0
        jra     plu2
1:      addq.l  #2,a0
        jra     plu2
pr82:   LIT16   d0                      /* rallonge : l'instruction precedente continue */
        move.w  d6,d5
        tst.w   d0
        jeq     plu2
        move.w  d0,E_TEMPO(a2)
        move.l  a0,E_SCRIPT(a2)
        move.b  d5,E_OP(a2)
        jra     pop
pr93:   move.b  d5,E_OP(a2)             /* acceleration */
        jra     p93b
pop:    tst.b   d5
        jpl     pdirige
        cmpi.b  #0x86,d5
        jeq     pavance
        cmpi.b  #0x80,d5
        jeq     pfixe
pop2:   move.w  d5,d0
        add.b   d0,d0                   /* (op - 0x80) x 2 */
        lea     ptab(pc),a0
        adda.w  (a0,d0.w),a0
        jmp     (a0)
p82:    move.b  d6,E_OP(a2)             /* rallonge : l'instruction precedente continue */
        movea.l E_SCRIPT(a2),a0
        LIT16   d0
        move.l  a0,E_SCRIPT(a2)
        add.w   d0,E_TEMPO(a2)
        jra     plit
p9d:    movea.l E_SCRIPT(a2),a0         /* boucle */
        subq.b  #1,E_B1(a2)
        jeq     1f
        LIT16   d0
        lea     -2(a0,d0.w),a0
        move.l  a0,E_SCRIPT(a2)
        jra     plit
1:      addq.l  #2,E_SCRIPT(a2)
        jra     plit
pb6:    moveq   #3,d0                   /* des debris une image sur quatre */
        and.w   E_TEMPO(a2),d0
        jeq     pautre
pb2:    cmpi.w  #10,(rang_c).w
        jcc     pautre
        cmpi.w  #1,E_TEMPO(a2)
        jeq     pautre
        move.w  E_VX(a2),d0
        add.w   d0,(a2)
        move.w  E_VY(a2),d0
        add.w   d0,E_Y(a2)
        rts
pb0:    cmpi.w  #10,(rang_c).w
        jcc     pautre
        cmpi.w  #1,E_TEMPO(a2)
        jeq     pautre
        rts
ptab:   .set    k,0x80
        .rept   128
        .if     k==0x82
        .word   p82-ptab
        .elseif k==0x93
        .word   p93-ptab
        .elseif k==0x9D
        .word   p9d-ptab
        .elseif k==0xB0
        .word   pb0-ptab
        .elseif k==0xB6
        .word   pb6-ptab
        .elseif k==0xB2
        .word   pb2-ptab
        .else
        .word   pautre-ptab
        .endif
        .set    k,k+1
        .endr
pautre: move.l  d6,-(sp)
        move.l  a2,-(sp)
        jsr     ennemi
        addq.l  #8,sp
        rts
phors:  move.l  a2,-(sp)
        jsr     hors_ecran
        addq.l  #4,sp
        rts
pbouge: move.l  a2,-(sp)
        jsr     bouge
        addq.l  #4,sp
        rts
p93:    movea.l E_SCRIPT(a2),a0         /* acceleration */
p93b:   LIT16   d2
        LIT16   d3
        move.l  a0,E_SCRIPT(a2)
        add.w   E_VX(a2),d2
        add.w   E_VY(a2),d3
        movem.w d2-d3,E_VX(a2)
        btst    #1,d4
        jne     pbouge
        jra     pav2
pavance: btst   #1,d4
        bne.s   91f
        movem.w E_VX(a2),d2-d3
pav2:   add.w   (a2),d2
        move.w  d2,d0
        addi.w  #0x1800,d0
        cmpi.w  #0x8000,d0
        bhi.s   92f
        move.w  d2,(a2)
        add.w   E_Y(a2),d3
        move.w  d3,d0
        addi.w  #0x3000,d0
        cmpi.w  #0x81C0,d0
        bhi.s   92f
        move.w  d3,E_Y(a2)
        jra     psuiteb
91:     jra     pbouge
92:     jra     phors
pfixe:  movem.w (a2),d2-d3
/* suite() : contacts */
psuite: move.w  d4,d0
        andi.w  #0x126,d0
        jne     psuitec
        move.w  E_F2(a2),d0
        andi.w  #0x5000,d0
        jne     psuitec
        tst.w   E_TIRS(a2)
        jne     ptire
ptire2: cmpi.w  #0x41C0,d3
        jge     pbas
pbas2:  move.w  d4,d0
        andi.w  #0x2400,d0
        jne     pbonus
pboite: move.w  E_IMG(a2),d0
        andi.w  #0xFFFE,d0
        add.w   d0,d0
        movea.l (a4,d0.w),a0
        movem.w (a0),d0-d1/d5-d6        /* dx dy demi-largeur demi-hauteur */
        add.w   d0,d2
        add.w   d1,d3
        move.w  d2,d0                   /* pas de debordement possible ? sinon le C */
        addi.w  #0x2600,d0
        cmpi.w  #0x7400,d0
        jcc     pfinc
        move.w  d3,d0
        addi.w  #0x2600,d0
        cmpi.w  #0x7400,d0
        jcc     pfinc
        move.w  d5,d0
        or.w    d6,d0
        cmpi.w  #0x1000,d0
        jcc     pfinc
        tst.w   d4
        jmi     pcorps                  /* 0x8000 : les tirs le traversent */
        tst.w   J_LAS(a6)
        jne     plaser
plas:
        movea.l a5,a0
        move.w  d2,d0                   /* loin du cadre de tous les tirs ? */
        add.w   d5,d0
        cmp.w   (a0),d0
        jlt     2f
        move.w  d2,d0
        sub.w   d5,d0
        cmp.w   2(a0),d0
        jgt     2f
        move.w  d3,d0
        add.w   d6,d0
        cmp.w   4(a0),d0
        jlt     2f
        move.w  d3,d0
        sub.w   d6,d0
        cmp.w   6(a0),d0
        jgt     2f
        btst    #0,(f1708_c).w
        jeq     pnet
        move.l  #btirs,d0               /* dans le cadre : un tir le touche-t-il ? */
        bsr     ptouche
        jne     pfinc
2:      move.w  d2,d0                   /* et du cadre de tous les lasers ? */
        add.w   d5,d0
        cmp.w   8(a0),d0
        jlt     pnet
        move.w  d2,d0
        sub.w   d5,d0
        cmp.w   10(a0),d0
        jgt     pnet
        move.w  d3,d0
        add.w   d6,d0
        cmp.w   12(a0),d0
        jlt     pnet
        move.w  d3,d0
        sub.w   d6,d0
        cmp.w   14(a0),d0
        jgt     pnet
        btst    #0,(f1708_c).w
        jeq     pnet
        move.l  #blas,d0
        bsr     ptouche
        jne     pfinc
        jra     pnet
psuiteb: move.w  d4,d0                  /* cas courant : rien de tout cela, un seul test */
        andi.w  #0x2526,d0
        bne.s   91f
        move.w  E_F2(a2),d0
        andi.w  #0x5000,d0
        bne.s   92f
        tst.w   E_TIRS(a2)
        bne.s   93f
        cmpi.w  #0x41C0,d3
        blt.s   pboiteb
        jra     pbasb
92:     jra     psuitec
93:     jra     ptireb
91:     move.w  d4,d0
        andi.w  #0x126,d0
        jne     psuitec
        move.w  E_F2(a2),d0
        andi.w  #0x5000,d0
        jne     psuitec
        tst.w   E_TIRS(a2)
        jne     ptireb
ptire2b: cmpi.w  #0x41C0,d3
        jge     pbasb
pbas2b:  move.w  d4,d0
        andi.w  #0x2400,d0
        jne     pbonus
pboiteb: move.w  E_IMG(a2),d0
        andi.w  #0xFFFE,d0
        add.w   d0,d0
        movea.l (a4,d0.w),a0
        movem.w (a0),d0-d1/d5-d6        /* dx dy demi-largeur demi-hauteur */
        add.w   d0,d2
        add.w   d1,d3
        tst.b   15(a0)                  /* image hors normes : le C */
        bne.s   91f
        tst.w   d4
        bmi.s   92f                     /* 0x8000 : les tirs le traversent */
        tst.w   J_LAS(a6)
        beq.s   plasb
        jra     plaserb
91:     jra     pfinc
92:     jra     pcorps
plasb:
        movea.l a5,a0
        move.w  d2,d0                   /* loin du cadre de tous les tirs ? */
        add.w   d5,d0
        cmp.w   (a0),d0
        jlt     2f
        move.w  d2,d0
        sub.w   d5,d0
        cmp.w   2(a0),d0
        jgt     2f
        move.w  d3,d0
        add.w   d6,d0
        cmp.w   4(a0),d0
        jlt     2f
        move.w  d3,d0
        sub.w   d6,d0
        cmp.w   6(a0),d0
        jgt     2f
        btst    #0,(f1708_c).w
        jeq     pnet
        move.l  #btirs,d0               /* dans le cadre : un tir le touche-t-il ? */
        bsr     ptouche
        jne     pfinc
2:      move.w  d2,d0                   /* et du cadre de tous les lasers ? */
        add.w   d5,d0
        cmp.w   8(a0),d0
        jlt     pnet
        move.w  d2,d0
        sub.w   d5,d0
        cmp.w   10(a0),d0
        jgt     pnet
        move.w  d3,d0
        add.w   d6,d0
        cmp.w   12(a0),d0
        jlt     pnet
        move.w  d3,d0
        sub.w   d6,d0
        cmp.w   14(a0),d0
        jgt     pnet
        btst    #0,(f1708_c).w
        jeq     pnet
        move.l  #blas,d0
        bsr     ptouche
        jne     pfinc
pnet:   andi.b  #0xC7,E_TOUCHE(a2)
pcorps: andi.w  #0x1001,d4
        jne     prien
        tst.b   J_INVINC(a6)
        jne     prien
        tst.b   J_MORT(a6)
        jne     prien
        move.w  d2,d0
        sub.w   (a6),d0
        jpl     1f
        neg.w   d0
1:      subi.w  #0x60,d0
        cmp.w   d5,d0
        jgt     prien
        btst    #0,(f1708_c).w
        jeq     prien
        move.w  d2,(tx_c).w
        move.w  d3,(ty_c).w
        move.w  d5,(tw_c).w
        move.w  d6,(th_c).w
        jmp     corps
ptouche: move.w d2,(tx_c).w                   /* Z : aucune boite de la liste d0 ne touche */
        move.w  d3,(ty_c).w
        move.w  d5,(tw_c).w
        move.w  d6,(th_c).w
        move.l  d0,-(sp)
        jsr     cherche_tir
        addq.l  #4,sp
        movea.l d0,a0
        move.l  8(a0),d0
        movea.l a5,a0
        rts
pbonus: btst    #13,d4                  /* intouchable : rien ; bonus : le C */
        jeq     pfinc
prien:  rts
pfinc:  move.l  a2,-(sp)
        jsr     suite_bonus
        addq.l  #4,sp
        rts
psuitec: cmpi.w #0x100,d0              /* accroche a un parent vivant : meme chose, en position absolue */
        jne     3f
        move.w  E_F2(a2),d0
        andi.w  #0x5000,d0
        jne     3f
        movea.l E_PARENT(a2),a0
        cmpi.b  #0xB0,E_OP(a0)
        jeq     3f
        btst    #1,E_F1(a0)
        jne     3f
        move.w  E_ID(a0),d0
        cmp.w   E_ID(a2),d0
        jne     3f
        tst.w   E_TIRS(a2)
        jeq     1f
        bsr     ptirer
1:      move.w  d4,d0
        andi.w  #0x2400,d0
        jne     pbonus
        movea.l a2,a0
2:      movea.l E_PARENT(a0),a0
        move.w  E_F1(a0),d0
        btst    #2,d0
        jne     4f
        add.w   (a0),d2
        add.w   E_Y(a0),d3
        btst    #8,d0
        jne     2b
        jra     pboite
4:      add.w   E_VX(a0),d2
        add.w   E_VY(a0),d3
        jra     pboite
3:      move.l a2,-(sp)
        jsr     suite
        addq.l  #4,sp
        rts
ptire:  bsr     ptirer
        jra     ptire2
ptireb: bsr     ptirer
        jra     ptire2b
plaser: tst.b   J_LAS(a6)
        jeq     1f
        jsr     boites_las_a
1:      tst.b   J_LAS+1(a6)
        jne     pfinc
        jra     plas
plaserb: tst.b   J_LAS(a6)
        jeq     1f
        jsr     boites_las_a
1:      tst.b   J_LAS+1(a6)
        jne     pfinc
        jra     plasb
ptirer: move.w  (rang_c).w,d0                 /* tir_auto() */
        jeq     2f
        cmpi.w  #10,d0
        jeq     1f
        btst    #0,(image_c+1).w
        jne     2f
        cmpi.w  #-2,E_TIRS(a2)
        jeq     2f
1:      move.l  a2,-(sp)
        jsr     tir_auto
        addq.l  #4,sp
2:      rts
pbas:   moveq   #9,d0
        and.w   d4,d0
        jeq     pbas2
        move.l  a2,-(sp)
        jsr     efface
        addq.l  #4,sp
        rts
pbasb:   moveq   #9,d0                   /* si bas, l'ecart avec un laser tres haut peut deborder : suite par la version qui le verifie */
        and.w   d4,d0
        jeq     pbas2
        move.l  a2,-(sp)
        jsr     efface
        addq.l  #4,sp
        rts

/* ---- tirs du joueur : 26 groupes de quatre places de 16 octets ; image negative : libre. Un test par groupe, deroule. */
        .equ T_VX,8
        .equ T_VY,10
        .equ T_F,12
        .equ T_IMG,14
        .macro  T1 o                    /* un tir, a o(a6) */
        tst.w   \o+T_IMG(a6)
        jmi     77f
        move.w  \o+T_F(a6),d0
        btst    #14,d0
        jne     76f
        andi.w  #0x3FFF,d0
        jeq     72f
        subq.w  #1,d0
        jeq     71f
        subq.w  #1,d0
        jeq     77f
        subq.w  #1,d0
        jeq     74f
        subq.w  #1,d0
        jeq     75f
        subq.w  #1,d0
        jne     72f
76:     subq.b  #1,\o+4(a6)            /* 5, et caches : duree en 4 */
        jeq     73f
        btst    #6,\o+T_F(a6)
        jne     77f
        jra     72f
75:     subq.b  #1,\o+7(a6)            /* 4 */
        jeq     73f
        jra     72f
74:     pea     \o(a6)
        jsr     tir3
        addq.l  #4,sp
        jra     77f
71:     move.w  \o+T_VY(a6),d0
        cmpi.w  #-0x100,d0
        jle     72f
        subq.w  #8,d0
        move.w  d0,\o+T_VY(a6)
72:     movem.w \o+T_VX(a6),d0-d1
        add.w   \o(a6),d0
        move.w  d0,\o(a6)
        add.w   d3,d0
        cmp.w   d4,d0                   /* -800 a 5800 */
        jhi     73f
        add.w   \o+2(a6),d1
        move.w  d1,\o+2(a6)
        add.w   d3,d1
        cmp.w   d5,d1                   /* -800 a 3A00 */
        jls     77f
73:     move.w  #-1,\o+T_IMG(a6)
77:
        .endm
        .globl  tirs_a
tirs_a: movem.l d2-d5/a5-a6,-(sp)
        lea     tir,a6
        move.w  #0x800,d3
        move.w  #0x6000,d4
        move.w  #0x4200,d5
        .set    k,0
        .rept   26
        move.w  64*k+14(a6),d0
        and.w   64*k+30(a6),d0
        and.w   64*k+46(a6),d0
        and.w   64*k+62(a6),d0
        jmi     78f
        T1      64*k
        T1      64*k+16
        T1      64*k+32
        T1      64*k+48
78:
        .set    k,k+1
        .endr
        movem.l (sp)+,d2-d5/a5-a6
        rts
/* boites de tous les tirs, dans btirs, et leur cadre dans cadres[0] : d4..d7 = x0 x1 y0 y1 */
        .macro  B1 o                    /* un tir : libre, ou fumee et autres tirs sans contact (bit 13) : rien */
        move.w  \o+T_IMG(a6),d0
        jmi     77f
        btst    #5,\o+T_F(a6)
        jne     77f
        andi.w  #0xFFFE,d0
        add.w   d0,d0
        add.w   d0,d0
        movem.w (a5,d0.w),d0-d3         /* dx-l, 2l, dy-h, 2h */
        add.w   \o(a6),d0
        add.w   d0,d1
        add.w   \o+2(a6),d2
        add.w   d2,d3
        movem.w d0-d3,(a1)
        addq.l  #8,a1
        lea     \o(a6),a0
        move.l  a0,(a1)+
        cmp.w   d4,d0
        bge.s   71f
        move.w  d0,d4
71:     cmp.w   d5,d1
        ble.s   72f
        move.w  d1,d5
72:     cmp.w   d6,d2
        bge.s   73f
        move.w  d2,d6
73:     cmp.w   d7,d3
        ble.s   77f
        move.w  d3,d7
77:
        .endm
        .globl  boites_tirs_a
boites_tirs_a:
        movem.l d2-d7/a5-a6,-(sp)
        lea     tir,a6
        lea     BOITE_T,a5
        lea     btirs,a1
        move.w  #0x7FFF,d4
        move.w  #-0x8000,d5
        move.w  d4,d6
        move.w  d5,d7
        .set    k,0
        .rept   26
        move.w  64*k+14(a6),d0
        and.w   64*k+30(a6),d0
        and.w   64*k+46(a6),d0
        and.w   64*k+62(a6),d0
        jmi     78f
        B1      64*k
        B1      64*k+16
        B1      64*k+32
        B1      64*k+48
78:
        .set    k,k+1
        .endr
        move.l  #0x80007FFF,(a1)+
        move.l  #0x80007FFF,(a1)+
        clr.l   (a1)
        movem.w d4-d7,(cadres_c).w
        movem.l (sp)+,d2-d7/a5-a6
        rts
/* ---- debris (B7A5) : a1 = lien vers le debris courant */
        .globl  debris_a
debris_a:
        movem.l d2-d7/a2,-(sp)
        lea     debact,a1
        lea     jou,a2
        move.w  #0x3FF,d3
        move.w  #0x3FFE,d6
        move.w  #0x39FE,d7
        move.w  2(a2),d5                /* jou.y + 160 - 100 */
        addi.w  #0x60,d5
        jra     5f
1:      movea.l d0,a0
        subq.b  #1,14(a0)
        jeq     8f
        move.w  8(a0),d0
        add.w   (a0),d0
        move.w  d0,d2
        add.w   d3,d2
        cmp.w   d6,d2
        jhi     8f
        move.w  d0,(a0)
        move.w  10(a0),d1
        add.w   2(a0),d1
        move.w  d1,d2
        add.w   d3,d2
        cmp.w   d7,d2
        jhi     8f
        move.w  d1,2(a0)
        sub.w   d5,d1                   /* frole le vaisseau ? */
        cmpi.w  #0x200,d1
        jls     6f
4:      lea     16(a0),a1
5:      move.l  (a1),d0
        jne     1b
        movem.l (sp)+,d2-d7/a2
        rts
6:      sub.w   (a2),d0
        addi.w  #0x180,d0
        cmpi.w  #0x300,d0
        jhi     4b
        tst.b   15(a0)
        jne     4b
        tst.b   J_MORT(a2)
        jne     4b
        cmpi.w  #6,(niveau_c).w
        jeq     4b
        move.b  #1,15(a0)
        addq.l  #1,8(a2)
        addq.w  #1,24(a2)
        jra     4b
8:      move.l  16(a0),(a1)             /* rendu a la liste libre */
        move.l  (deblib_c).w,16(a0)
        move.l  a0,(deblib_c).w
        jra     5b

/* ---- tirs ennemis (9E99) */
        .globl  balles_a
balles_a:
        movem.l d2-d7/a2-a4,-(sp)
        lea     balact,a3
        lea     IMB,a4
        move.w  #0x1FF,d3
        move.w  (jou_c).w,d4
        move.w  #0x3BBE,d5
        move.w  #0x35BE,d6
        move.w  #2*992,d7
        jra     5f
1:      movea.l d0,a2
        movem.w 8(a2),d0-d1
        add.w   (a2),d0
        add.w   2(a2),d1
        move.w  d0,d2
        add.w   d3,d2
        cmp.w   d5,d2                   /* -1FF a 39BF */
        jhi     8f
        move.w  d1,d2
        add.w   d3,d2
        cmp.w   d6,d2                   /* -1FF a 33BF */
        jhi     8f
        movem.w d0-d1,(a2)
        move.w  12(a2),d1
        cmpi.w  #24,d1
        beq.s   6f
        move.w  d0,d2                   /* a plus de 992 du vaisseau en x : hors d'atteinte pour tous les types (dx + demi-largeur + 60 <= 992) */
        sub.w   d4,d2
        addi.w  #992,d2
        cmp.w   d7,d2
        bls.s   3f
4:      lea     14(a2),a3
5:      move.l  (a3),d0
        jne     1b
        movem.l (sp)+,d2-d7/a2-a4
        rts
3:      andi.w  #0xFFFE,d1
        add.w   d1,d1
        movea.l (a4,d1.w),a0
        add.w   (a0),d0                 /* trop loin en x ? */
        sub.w   d4,d0
        bpl.s   2f
        neg.w   d0
2:      subi.w  #0x60,d0
        cmp.w   4(a0),d0
        jle     7f
        jra     4b
6:      cmpi.b  #3,5(a2)
        jne     4b
8:      move.l  14(a2),(a3)
        move.l  (ballib_c).w,14(a2)
        move.l  a2,(ballib_c).w
        jra     5b
7:      move.l  a2,-(sp)
        jsr     balle_touche
        addq.l  #4,sp
        tst.b   d0
        jne     8b
        jra     4b

/* ---- etoiles, cas courant : y += vitesse ; a1 = lien vers l'etoile courante */
        .globl  etoiles_a
etoiles_a:
        move.l  d2,-(sp)
        lea     etoact,a1
        move.w  #0x3200,d1
        move.l  (a1),d0
        jeq     9f
1:      movea.l d0,a0
        move.w  4(a0),d2
        add.w   2(a0),d2
        move.w  d2,2(a0)
        cmp.w   d1,d2
        jge     8f
        lea     14(a0),a1
        move.l  (a1),d0
        jne     1b
9:      move.l  (sp)+,d2
        rts
8:      move.l  14(a0),d0
        move.l  d0,(a1)
        move.l  (etolib_c).w,14(a0)
        move.l  a0,(etolib_c).w
        tst.l   d0
        jne     1b
        jra     9b

/* ---- boites des segments de laser en vol, dans blas, et leur cadre dans cadres[1] ; las_loin : calcul qui pourrait deborder */
        .globl  boites_las_a
boites_las_a:
        movem.l d2-d7/a2-a6,-(sp)
        lea     las,a2
        lea     lseg,a3
        lea     blas,a1
        movea.l IMT+72,a0               /* IMT[18] */
        movem.w (a0),a4-a6
        move.w  6(a0),-(sp)             /* a4 = dx, a5 = dy, a6 = demi-largeur, (sp) = demi-hauteur */
        move.w  #0x7FFF,d4
        move.w  #-0x8000,d5
        move.w  d4,d6
        move.w  d5,d7
        clr.w   (jou_c+J_LAS).w
1:      cmpi.w  #-1,12(a2)
        jeq     7f
        move.w  14(a2),d3               /* nombre de segments */
        jeq     7f
        move.l  a3,-(sp)
        subq.w  #1,d3
2:      move.w  (a3),d0
        add.w   a4,d0
        move.w  2(a3),d1
        add.w   a5,d1
        sub.w   a6,d0
        move.w  d0,(a1)+
        cmp.w   d4,d0
        jge     3f
        move.w  d0,d4
3:      add.w   a6,d0
        add.w   a6,d0
        move.w  d0,(a1)+
        cmp.w   d5,d0
        jle     3f
        move.w  d0,d5
3:      move.w  4(sp),d2
        sub.w   d2,d1
        move.w  d1,(a1)+
        cmp.w   d6,d1
        jge     3f
        move.w  d1,d6
3:      add.w   d2,d1
        add.w   d2,d1
        move.w  d1,(a1)+
        cmp.w   d7,d1
        jle     3f
        move.w  d1,d7
3:      move.l  a3,(a1)+
        addq.l  #8,a3
        dbra    d3,2b
        movea.l (sp)+,a3
7:      lea     64(a3),a3
        lea     18(a2),a2
        cmpa.l  #las+90,a2
        jne     1b
        move.l  #0x80007FFF,(a1)+
        move.l  #0x80007FFF,(a1)+
        clr.l   (a1)
        movem.w d4-d7,(cadres_c+8).w
        move.w  (sp)+,d2
        cmp.w   d4,d5                   /* aucun segment */
        blt.s   4f
        add.w   a6,d4                   /* las_loin : un centre hors de -3000..5800 ou -3000..4700 (plus bas, l'ecart avec un ennemi tres haut peut deborder) */
        cmpi.w  #-0x3000,d4
        blt.s   3f
        sub.w   a6,d5
        cmpi.w  #0x5800,d5
        bgt.s   3f
        add.w   d2,d6
        cmpi.w  #-0x3000,d6
        blt.s   3f
        sub.w   d2,d7
        cmpi.w  #0x4700,d7
        ble.s   4f
3:      st      (jou_c+J_LAS+1).w
4:
        movem.l (sp)+,d2-d7/a2-a6
        rts

/* ---- compte_lignes(sat, fin, z) : voir lignes_pleines() */
        .globl  compte_lignes
compte_lignes:
        movem.l d2-d4/a2-a3,-(sp)
        movea.l 24(sp),a0
        movea.l 28(sp),a1
        movea.l 32(sp),a2
        moveq   #126,d2
1:      move.w  (a0)+,d0
        addq.w  #3,d0
        lsr.w   #2,d0
        and.w   d2,d0
        lea     (a2,d0.w),a3
        move.b  (a0)+,d1
        addq.l  #5,a0
        moveq   #0,d3
        move.b  d1,d3
        lsr.b   #2,d3
        addi.w  #513,d3
        andi.w  #3,d1
2:      add.w   d3,(a3)+
        dbra    d1,2b
        cmpa.l  a1,a0
        jcs     1b
        movem.l (sp)+,d2-d4/a2-a3
        rts

/* ---- const S16 *cible_proche(x, y, liste, nombre, precedente) : voir chasse() */
        .globl  cible_proche
cible_proche:
        movem.l d2-d7/a2-a4,-(sp)
        move.w  42(sp),d6               /* x */
        move.w  46(sp),d7               /* y */
        moveq   #-1,d3                  /* meilleure distance */
        moveq   #-1,d4                  /* ecart, en 64e, a partir duquel une cible est trop loin */
        suba.l  a3,a3
        move.w  54(sp),d5
        jeq     9f
        move.w  58(sp),d0
        cmp.w   d5,d0
        jcc     1f
        add.w   d0,d0
        add.w   d0,d0
        movea.l 48(sp),a2
        adda.w  d0,a2
        addq.l  #4,a2
        bsr     cdist
1:      movea.l 48(sp),a2
        subq.w  #1,d5
2:      move.w  d6,d0
        sub.w   (a2)+,d0
        jpl     3f
        neg.w   d0
3:      cmp.w   d4,d0
        jcc     6f
        move.w  d7,d1
        sub.w   (a2)+,d1
        jpl     4f
        neg.w   d1
4:      cmp.w   d4,d1
        jcc     5f
        bsr     cdist
5:      dbra    d5,2b
9:      move.l  a3,d0
        movem.l (sp)+,d2-d7/a2-a4
        rts
6:      addq.l  #2,a2
        dbra    d5,2b
        jra     9b
cdist:  moveq   #0,d1                   /* a2 = apres la cible ; ecarts de moins de 256 : table */
        move.w  d7,d1
        sub.w   -2(a2),d1
        asr.w   #6,d1
        jpl     1f
        neg.w   d1
1:      move.w  d6,d0
        sub.w   -4(a2),d0
        asr.w   #6,d0
        jpl     2f
        neg.w   d0
2:      cmpi.w  #256,d1
        jcc     clent
        cmpi.w  #256,d0
        jcc     clent
#ifdef SUB                              /* table symetrique, en octets : distance moins le plus grand des deux ecarts */
        cmp.w   d0,d1
        jcc     1f
        exg     d0,d1
        andi.l  #0xFFFF,d1              /* le haut de d0 n'est pas nul */
1:      movea.w d1,a0
        lsl.w   #8,d1
        add.w   d0,d1
        addi.l  #DISTB,d1
        exg     d1,a0
        moveq   #0,d0
        move.b  (a0),d0
        add.w   d1,d0
#else
        lsl.w   #8,d1
        add.w   d0,d1
        add.l   d1,d1
        lea     DISTS,a0
        moveq   #0,d0
        move.w  (a0,d1.l),d0
#endif
        jra     cfin
clent:  move.l  d3,-(sp)
        moveq   #0,d1
        move.w  d7,d1
        sub.w   -2(a2),d1
        asr.w   #6,d1
        jpl     1f
        neg.w   d1
1:      move.l  d1,-(sp)
        moveq   #0,d0
        move.w  d6,d0
        sub.w   -4(a2),d0
        asr.w   #6,d0
        jpl     2f
        neg.w   d0
2:      move.l  d0,-(sp)
        jsr     dist_b
        lea     12(sp),sp
cfin:   cmp.l   d3,d0
        jhi     3f
        move.l  d0,d3
        lea     -4(a2),a3
        moveq   #-1,d4
        cmpi.l  #1022,d0
        jhi     3f
        addq.w  #1,d0
        lsl.w   #6,d0
        move.w  d0,d4
3:      rts

/* ---- morceaux d'un objet compose (morceaux, jeu.c) : avance tant qu'un morceau est loin des tirs, des lasers et du joueur. 0 : tous vus ; 1 : celui-ci est a voir.
   trois boites agrandies de la taille du morceau : tirs, lasers, joueur (x0, x1, y0, y1) */
        .macro  LOIN o,t                /* saute en 7f si d0,d1 est hors de la boite ; dedans : cherche dans la liste t */
        cmp.w   \o(sp),d0
        blt.s   7f
        cmp.w   \o+2(sp),d0
        bgt.s   7f
        cmp.w   \o+4(sp),d1
        blt.s   7f
        cmp.w   \o+6(sp),d1
        .ifnb   \t
        bgt.s   7f
        lea     \t,a5
        jbsr    mcherche
        jne     mvoir
        .else
        jle     mvoir
        .endif
7:
        .endm
/* a5 : liste de boites (BTIR, la derniere touche toujours et a t = 0) ; d0,d1 centre ; Z : aucune ne touche */
mcherche:
        movem.l d3-d6,-(sp)
        move.w  20(a0),d2
        move.w  d0,d3
        add.w   d2,d3
        move.w  d0,d4
        sub.w   d2,d4
        move.w  22(a0),d2
        move.w  d1,d5
        add.w   d2,d5
        move.w  d1,d6
        sub.w   d2,d6
        bra.s   2f
1:      lea     12(a5),a5
2:      cmp.w   (a5),d3
        blt.s   1b
        cmp.w   2(a5),d4
        bgt.s   1b
        cmp.w   4(a5),d5
        blt.s   1b
        cmp.w   6(a5),d6
        bgt.s   1b
        movem.l (sp)+,d3-d6
        tst.l   8(a5)
        rts
        .globl  morceaux_a
morceaux_a:
        movea.l 4(sp),a0
        movem.l d2-d7/a2-a5,-(sp)
        lea     -24(sp),sp
        movem.w 16(a0),d3-d6            /* mx, my, w, h (le mot 12 : n, 14 : raw) */
        lea     cadres,a1
        movea.l sp,a2
        .rept   2
        move.w  (a1)+,d0
        sub.w   d5,d0
        move.w  d0,(a2)+
        move.w  (a1)+,d0
        add.w   d5,d0
        move.w  d0,(a2)+
        move.w  (a1)+,d0
        sub.w   d6,d0
        move.w  d0,(a2)+
        move.w  (a1)+,d0
        add.w   d6,d0
        move.w  d0,(a2)+
        .endr
        tst.w   24(a0)
        beq.s   1f
        addi.w  #0x60,d5
        addi.w  #0x40,d6
        move.w  26(a0),d0
        move.w  d0,d1
        sub.w   d5,d0
        move.w  d0,(a2)+
        add.w   d5,d1
        move.w  d1,(a2)+
        move.w  28(a0),d0
        move.w  d0,d1
        sub.w   d6,d0
        move.w  d0,(a2)+
        add.w   d6,d1
        move.w  d1,(a2)+
        bra.s   2f
1:      move.w  #0x7FFF,(a2)            /* joueur intouchable : boite vide */
2:      movea.l (a0),a1                 /* SEG */
        movea.l 4(a0),a2
        movea.l 8(a0),a3
        move.w  12(a0),d7
        move.w  14(a0),d6
        move.w  #0x9600,d5              /* centre de -2600 a 6FFF : aucun ecart n'atteint 7E00 (hors2), a condition que les lasers ne soient pas trop loin en haut ou a gauche */
        move.w  #-0xC00,d0
        cmp.w   cadres+8,d0
        bgt.s   1f
        cmp.w   cadres+12,d0
        ble.s   3f
1:      move.w  #0x7400,d5
3:      movea.w #0x2600,a4
        subq.w  #1,d7
        jcs     mfin
mbcl:   moveq   #0x20,d2
        and.b   (a3),d2                 /* 2000 : intouchable, sauf changement d'image sans effet */
        jne     msaut
        move.b  (a2),d0
        lsl.w   #8,d0
        move.b  1(a2),d0
        cmp.w   d6,d0
        jne     mvoir
        move.w  (a1),d0
        add.w   d3,d0
        move.w  a4,d2
        add.w   d0,d2
        cmp.w   d5,d2
        jcc     mvoir
        move.w  2(a1),d1
        add.w   d4,d1
        move.w  a4,d2
        add.w   d1,d2
        cmp.w   d5,d2
        jcc     mvoir
        tst.b   (a3)                    /* 8000 : les tirs passent */
        bmi.s   3f
        LOIN    0,btirs
        LOIN    8,blas
3:      LOIN    16
msaut:  addq.l  #8,a1
        addq.l  #2,a2
        addq.l  #2,a3
        dbra    d7,mbcl
mfin:   moveq   #0,d0
        bra.s   msort
mvoir:  move.l  a1,(a0)
        move.l  a2,4(a0)
        move.l  a3,8(a0)
        addq.w  #1,d7
        move.w  d7,12(a0)
        moveq   #1,d0
msort:  lea     24(sp),sp
        movem.l (sp)+,d2-d7/a2-a5
        rts

/* ENN *dans_a(U8 *o,S16 n) : premiere place libre (FF) parmi n a partir de o ; elle est prise ; 0 s'il n'y en a pas */
        .globl  dans_a
dans_a: movea.l 4(sp),a0
        move.w  10(sp),d1
        ble.s   2f
        subq.w  #1,d1
        moveq   #-1,d0
1:      cmp.b   (a0)+,d0
        dbeq    d1,1b
        bne.s   2f
        move.b  #1,-(a0)
        suba.l  #occ,a0
        move.w  a0,d0
        mulu.w  #56,d0
        addi.l  #enn,d0
        rts
2:      moveq   #0,d0
        rts

/* void etoiles_tour(masque, pas, cy, tout) : voir eto_solde, jeu.c */
        .globl  etoiles_tour
etoiles_tour:
        movem.l d2-d7/a2-a3,-(sp)
        move.w  38(sp),d7
        move.w  42(sp),d6
        move.w  46(sp),d5
        move.w  50(sp),d3
        move.w  etocx,d4
        lea     MVT,a1
        lea     12800,a3
        move.l  etoact,d0
        movea.l d0,a0
        beq.s   9f
1:      move.w  8(a0),d0
        add.w   d6,d0
        andi.w  #0x3FF,d0
        move.w  d0,8(a0)
        move.w  a0,d1
        and.w   d7,d1
        bne.s   3f
        add.w   d0,d0
        add.w   d0,d0
        movem.w (a1,d0.w),d0-d1
        move.w  12(a0),d2
        muls.w  d2,d1
        asr.l   #4,d1
        add.w   d5,d1
        move.w  d1,2(a0)
        cmp.w   a3,d1                   /* hors de l'ecran en hauteur : x ne sert a rien */
        bcs.s   2f
        tst.w   d3
        beq.s   3f
2:      muls.w  d2,d0
        asr.l   #4,d0
        add.w   d4,d0
        move.w  d0,(a0)
        move.w  #0x8000,20(a0)
3:      move.l  14(a0),d0
        movea.l d0,a0
        bne.s   1b
9:      movem.l (sp)+,d2-d7/a2-a3
        rts

/* void las_segs_a(LAS *l, i) : segments d'un laser, releves dans la trace de sa tete (64 places) */
        .globl  las_segs_a
las_segs_a:
        movea.l 4(sp),a0
        move.w  10(sp),d1
        movem.l d2-d4/a2-a4,-(sp)
        move.w  14(a0),d2               /* nseg */
        beq.s   9f
        subq.w  #1,d2
        moveq   #0x7E,d4
        move.w  12(a0),d0               /* tete, pas : deux octets par place */
        move.w  10(a0),d3
        lsl.w   #6,d1
        lea     lha,a4
        adda.w  d1,a4
        lea     lseg,a1
        adda.w  d1,a1
        add.w   d1,d1
        lea     lhx,a2
        adda.w  d1,a2
        lea     lhy,a3
        adda.w  d1,a3
1:      and.w   d4,d0
        move.w  (a2,d0.w),(a1)+
        move.w  (a3,d0.w),(a1)+
        move.w  d0,d1
        lsr.w   #1,d1
        move.b  (a4,d1.w),(a1)
        addq.l  #4,a1
        add.w   d3,d0
        dbra    d2,1b
9:      movem.l (sp)+,d2-d4/a2-a4
        rts

/* void las_refais(q, l) : apres un contact, le laser l a bouge : ses boites sont refaites a partir de q, celles des segments disparus ne touchent plus rien ; le cadre ne fait que grandir */
        .globl  las_refais
las_refais:
        movem.l d2-d7/a2-a4,-(sp)
        movea.l 40(sp),a1
        movea.l 44(sp),a4
        lea     cadres+8,a2
        movea.l IMT+72,a0
        movem.w (a0),d3-d6              /* dx, dy, demi-largeur, demi-hauteur */
        move.w  14(a4),d7               /* segments restants */
        tst.w   12(a4)
        bpl.s   1f
        moveq   #0,d7                   /* tete = -1 */
1:      move.l  8(a1),d0
        jeq     9f
        movea.l d0,a3
        tst.w   d7
        jeq     4f
        subq.w  #1,d7
        move.w  (a3),d0
        add.w   d3,d0
        move.w  d0,d2
        addi.w  #0x3000,d2
        cmpi.w  #0x8800,d2
        bls.s   6f
        st      (jou_c+J_LAS+1).w
6:      move.w  2(a3),d1
        add.w   d4,d1
        move.w  d1,d2
        addi.w  #0x3000,d2
        cmpi.w  #0x7700,d2
        bls.s   6f
        st      (jou_c+J_LAS+1).w
6:      sub.w   d5,d0
        move.w  d0,(a1)+
        cmp.w   (a2),d0
        bge.s   6f
        move.w  d0,(a2)
6:      add.w   d5,d0
        add.w   d5,d0
        move.w  d0,(a1)+
        cmp.w   2(a2),d0
        ble.s   6f
        move.w  d0,2(a2)
6:      sub.w   d6,d1
        move.w  d1,(a1)+
        cmp.w   4(a2),d1
        bge.s   6f
        move.w  d1,4(a2)
6:      add.w   d6,d1
        add.w   d6,d1
        move.w  d1,(a1)+
        cmp.w   6(a2),d1
        ble.s   6f
        move.w  d1,6(a2)
6:      addq.l  #4,a1
        jra     1b
4:      move.l  a3,d1                   /* segments disparus, jusqu'au laser suivant */
        subi.l  #lseg,d1
        andi.w  #0x38,d1
        bne.s   5f
        cmpa.l  40(sp),a1               /* rang 0 : le laser suivant, sauf si c'est la premiere boite */
        bne.s   9f
5:      move.l  #0x7FFF8000,(a1)
        lea     12(a1),a1
        jra     1b
9:      movem.l (sp)+,d2-d7/a2-a4
        rts

/* cible_large(x, y, liste, n) */
        .globl  cible_large
cible_large:
        movem.l d2-d7,-(sp)
        move.w  30(sp),d4
        move.w  34(sp),d5
        movea.l 36(sp),a0
        move.w  42(sp),d1
        subq.w  #1,d1
        move.w  #0x7FFF,d6
1:      move.w  d4,d2
        sub.w   (a0)+,d2
        asr.w   #6,d2
        bpl.s   2f
        neg.w   d2
2:      move.w  d5,d3
        sub.w   (a0)+,d3
        asr.w   #6,d3
        bpl.s   2f
        neg.w   d3
2:      add.w   d2,d2
        add.w   d2,d2
        add.w   d3,d2
        cmp.w   d6,d2
        bgt.s   3f
        move.w  d2,d6
        move.l  a0,d7
3:      dbra    d1,1b
        move.l  d7,d0
        subq.l  #4,d0
        movem.l (sp)+,d2-d7
        rts
