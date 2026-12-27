        .section .rodata
        .balign 4
        .globl VOL_COL,VOL_RANG,BAL_COUCHES
VOL_COL: .incbin "src/vol_col.bin"
VOL_RANG: .incbin "src/vol_rang.bin"
        .balign 4
BAL_COUCHES: .include "src/bal_couches.inc"
