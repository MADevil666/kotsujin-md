import sys,struct,os
from PIL import Image
W='test/res/depart'; rom=open('kotsujin.bin','rb').read(); Y={}
for l in open('out/symbol.txt'):
    p=l.split()
    if len(p)>=3: Y[p[2]]=int(p[0],16)
sv,bl,B,T=(Y[k] for k in('sv','bl','BLOCS','SPR_TUILES')); sv&=0xFFFF; print(hex(sv),hex(B),hex(T))
for c in('pdemo','pcode','ppartie','ndemo','ncode','npartie'):
    for n in range(3):
        try: v=open(f'{W}/{c}{n}.vram','rb').read(); r=open(f'{W}/{c}{n}.ram','rb').read()
        except OSError: print(c,n,'absent'); continue
        k=8; bad=[]; tot=0
        while k:
            t,m,b,s=struct.unpack('>4H',r[sv+k:sv+k+8])
            if b!=0xFFFF:
                pos,nn=struct.unpack('>IH',rom[B+(b>>2)*6:B+(b>>2)*6+6]); tot+=1; x=rom[T+pos:T+pos+nn*32]; y=v[t*32:t*32+nn*32]
                if x!=y: d=[i for i in range(nn) if x[i*32:i*32+32]!=y[i*32:i*32+32]]; bad.append((b>>2,hex(t*32),nn,d[:12]))
            k=s
        print(c,n,tot,'blocs, faux',len(bad),bad[:6])
    try:
        p=Image.new('RGB',(960,224)); [p.paste(Image.open(f'{W}/{c}{i}.png').convert('RGB'),(i*320,0)) for i in range(3)]; p.save(f'{W}/{c}.png')
    except OSError: pass
print('panneau visible avant l ouverture :',sum(1 for i in range(1,61) if any(Image.open(f'{W}/boot{i}.png').convert('RGB').crop(c).getbbox() for c in ((0,0,320,204),(0,212,320,224)))),'trames sur 60 (0 attendu)')
