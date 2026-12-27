    .section .rodata
    .align 4
    .globl SPR_TUILES
SPR_TUILES: .incbin "src/sprites.bin"
    .balign 32
    .globl DECORS
DECORS: .incbin "src/decors.bin"
    .align 4
    .globl CARTES
CARTES: .incbin "src/cartes.bin"
    .align 4
    .globl PANNEAU
PANNEAU: .incbin "src/panneau.bin"
    .align 4
    .globl ETOILES
ETOILES: .incbin "src/etoiles.bin"
    .align 4
    .globl DISTS
DISTS: .incbin "src/dist.bin"
    .align 4
    .globl FUMEES
FUMEES: .incbin "src/fumee.bin"
    .align 4
    .globl TRACE1
TRACE1: .incbin "src/trace1.bin"
    .globl TRACE2
TRACE2: .incbin "src/trace2.bin"
    .globl TRACE4
TRACE4: .incbin "src/trace4.bin"
    .globl TRACE7
TRACE7: .incbin "src/trace7.bin"
    .align 4
    .globl TITRE
TITRE: .incbin "src/titre.bin"
    .align 4
    .globl IDEO
IDEO: .incbin "src/ideo.bin"
    .align 4
    .globl FOND_TITRE
FOND_TITRE: .incbin "src/fond_titre.bin"
    .align 4
    .globl OMEDETO
OMEDETO: .incbin "src/omedeto.bin"
    .align 4
    .align 4
    .globl PAN_POLICE
PAN_POLICE: .incbin "src/pan_police.bin"
    .align 4
    .align 4
    .balign 256
    .globl musiques
musiques: .incbin "src/musiques.bin"
    .align 4
    .balign 32
    .globl FILM_T
FILM_T: .incbin "src/film_t.bin"
    .balign 4
    .globl FILM
FILM: .incbin "src/film.bin"
    .balign 32
    .globl BAL_TUILES
BAL_TUILES: .incbin "src/bal_tuiles.bin"
    .balign 4
    .globl BAL_POINTS
BAL_POINTS: .incbin "src/bal_points.bin"
    .align 4
    .align 4
    .globl VOL_COL
VOL_COL: .incbin "src/vol_col.bin"
    .align 4
    .globl VOL_RANG
VOL_RANG: .incbin "src/vol_rang.bin"
    .align 4
    .ifndef ESSAI                       /* oracle/compile68.sh : sans le programme du Mega-CD */
    .globl DISTB
DISTB: .incbin "src/distb.bin"
    .align 4
    .globl SUB_BIN
SUB_BIN: .incbin "out/sub/sub.bin"
    .align 4
    .globl SUB_BIN_FIN
SUB_BIN_FIN:
    .globl SUB_DEBUT
SUB_DEBUT: .incbin "out/sub/debut.bin"
    .align 4
    .globl SUB_DEBUT_FIN
SUB_DEBUT_FIN:
    .endif
    .globl BAL_COUCHES
BAL_COUCHES: .include "src/bal_couches.inc"
