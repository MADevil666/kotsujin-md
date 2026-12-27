OUTPUT_ARCH(m68k)
/* memoire du deuxieme processeur : 200 a FFFF variables (celles lues en adressage court sous 8000), 10000 programme et tables, puis les donnees du niveau en cours */
MEMORY { sys : ORIGIN = 0, LENGTH = 0x200 vive : ORIGIN = 0x200, LENGTH = 0xFE00 prog : ORIGIN = 0x10000, LENGTH = 0x6F800 }
SECTIONS {
  .debut 0 : { *(.text.debut) } > sys
  .bss 0x200 (NOLOAD) : { *(.bss.enn .bss.sats .bss.occ .bss.pat .bss.jou .bss.bl .bss.cadres)
    *(EXCLUDE_FILE(*sub.o) .bss.a* EXCLUDE_FILE(*sub.o) .bss.balact EXCLUDE_FILE(*sub.o) .bss.ballib) *(.bss.[c-g]* .bss.[i]* .bss.[m-o]* .bss.r* .bss.sat* .bss.t[hwxy] .bss.temps .bss.eto) . = ALIGN(4); _court = .; *(.bss .bss.*) *(COMMON) . = ALIGN(4); _finbss = .; } > vive
  .text 0x10000 : { *(.text .text.*) *(.rodata .rodata.*) . = ALIGN(4); *(.data .data.*) . = ALIGN(4); _fin = .; } > prog
  ZONE_D = _fin; ZONE_A = ZONE_D + 0x5C00; ZONE_CARTE = ZONE_A + 0x2C80; _tout = ZONE_CARTE + 65592;
  DISTB = 0xC0000; BAL_POINTS = 0xD0000; SPR_TUILES = 0;
  /DISCARD/ : { *(.comment) *(.eh_frame*) }
}
PROVIDE(decor_carte_c = decor_carte);
PROVIDE(gros_masque_c = gros_masque);
PROVIDE(eto_masque_c = eto_masque);
PROVIDE(fum_masque_c = fum_masque);
PROVIDE(bout_masque_c = bout_masque);
PROVIDE(ecl_masque_c = ecl_masque);
PROVIDE(deb_masque_c = deb_masque);
PROVIDE(plein_d_c = plein_d);
PROVIDE(plein_g_c = plein_g);
PROVIDE(perdus0_c = perdus0);
PROVIDE(aff_perdus_c = aff_perdus);
PROVIDE(aff_manques_c = aff_manques);
PROVIDE(cadres_c = cadres);
PROVIDE(th_c = th);
PROVIDE(tw_c = tw);
PROVIDE(ty_c = ty);
PROVIDE(tx_c = tx);
PROVIDE(pat_c = pat);
PROVIDE(defilpx_c = defilpx);
PROVIDE(balact_c = balact);
PROVIDE(ballib_c = ballib);
PROVIDE(rang_c = rang);
PROVIDE(f1708_c = f1708);
PROVIDE(jou_c = jou);
PROVIDE(niveau_c = niveau);
PROVIDE(etolib_c = etolib);
PROVIDE(etoact_c = etoact);
PROVIDE(image_c = image);
PROVIDE(debact_c = debact);
PROVIDE(deblib_c = deblib);
PROVIDE(eto_tuile_c = eto_tuile);
PROVIDE(fum_tuile_c = fum_tuile);
PROVIDE(satp_c = satp);
PROVIDE(neto_c = neto);
PROVIDE(temps_c = temps);
PROVIDE(aniv_c = aniv);
PROVIDE(bl_c = bl);
