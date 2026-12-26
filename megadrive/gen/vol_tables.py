"""python gen/vol_tables.py (depuis megadrive) : tables de vol_touche (affiche_a.s), pour une entree de la table des sprites.
vol_col.bin : colonnes prises (un bit chacune, 0 a 31), [largeur-1 << 10 | x] ; vol_rang.bin : rangs pris (nombre - 1, premier x 4 ; -1 : aucun de 0 a 24), [hauteur-1 << 9 | y]"""
import struct
c=bytearray(); r=bytearray()
for w in range(4):
    for x in range(1024):
        a=x-128; b=(a+(w+1)*8-1)>>3; a>>=3; m=0
        for k in range(max(a,0),min(b,31)+1): m|=1<<k
        c+=struct.pack('>I',m)
for h in range(4):
    for y in range(512):
        a=y-140; b=a+(h+1)*8-1
        if b<0 or (a>>3)>24: r+=struct.pack('>hh',-1,0); continue
        a=max(a>>3,0); b=min(b>>3,24); r+=struct.pack('>hh',b-a,a*4)
open('src/vol_col.bin','wb').write(c); open('src/vol_rang.bin','wb').write(r); print(len(c),len(r))
