"""habits.py SORTIE : recompose les habillages du panneau depuis src/panneau.bin (cartes 0, 1, 2 cote a cote) pour les regarder"""
import sys,re,numpy as np
from PIL import Image
b=open('src/panneau.bin','rb').read(); v=[int(x) for x in re.search(r'SPR_PAL\[16\]=\{([^}]*)',open('src/sprites_d.c').read()).group(1).split(',')]; t=[int(x) for x in re.search(r'PAL_TOUCHE\[16\]=\{([^}]*)',open('src/donnees.c').read()).group(1).split(',')]
c=lambda x:[(x>>1&7)*36,(x>>5&7)*36,(x>>9&7)*36]; u=[int(x) for x in re.search(r'HAB_PAL\[16\]=\{([^}]*)',open('src/donnees.c').read()).group(1).split(',')]; P={4:np.array([c(x) for x in u]),2:np.array([c(x) for x in v]),3:np.array([c(x) for x in t]),1:np.array([[0,0,0]]*11+[[252,252,252],[36,36,72],[0,0,0],[0,252,252],[252,0,252]])}
D=[int(x) for x in re.search(r'HAB_DST\[7\]=\{([^}]*)',open('src/donnees.c').read()).group(1).split(',')]; W=Image.new('RGB',(15*100,208))
for h in range(5):
    q=b[h*11248:]; T=np.array([[x>>4,x&15] for x in q[:7072]]).reshape(221,8,8); V={36+i:T[i] for i in range(214)}; V.update({d:T[214+i] for i,d in enumerate(D)}); C=np.frombuffer(q[7072:7072+1872],'>u2').reshape(3,26,12)
    for k in range(3):
        I=np.zeros((208,96,3),'uint8')
        for y in range(26):
            for x in range(12):
                m=int(C[k,y,x]); z=V.get(m&0x7FF,np.zeros((8,8),int)); z=z[:,::-1] if m&0x800 else z; z=z[::-1] if m&0x1000 else z; I[y*8:y*8+8,x*8:x*8+8]=P[4 if h>2 and m>>13&3==3 else m>>13&3][z]
        W.paste(Image.fromarray(I),((h*3+k)*100,0))
W.save(sys.argv[1])
