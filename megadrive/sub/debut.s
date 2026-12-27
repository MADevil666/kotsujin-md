| deuxieme processeur : vecteurs et depart, copies en 0 de sa memoire (512 Ko)
        .section .text.debut,"ax"
        .long   0x00080000, debut
        .rept   62
        .long   erreur
        .endr
        .globl debut
debut:  move.w  #0x2700,%sr
        move.w  #0,0xFFFF8032          | aucune interruption
        lea     0x200,%a0              | memoire vive a zero
        move.w  #(0x10000-0x200)/4-1,%d0
1:      clr.l   (%a0)+
        dbra    %d0,1b
        jbsr    principal
erreur: move.w  #0xDEAD,0xFFFF802E
1:      bra.s   1b
