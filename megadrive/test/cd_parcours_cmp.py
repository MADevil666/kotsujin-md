import pickle,numpy as np
from PIL import Image
for sc in('suite','options','perdu','demos','pause7'):
    try: A,B=(pickle.load(open(f'test/res/p_{sc}_{m}.pkl','rb')) for m in('cd','sans'))
    except OSError as e: print(sc,'MANQUE',e); continue
    print('==',sc); 
    for x,y in zip(A[2],B[2]): print('  cd  ',x,'| sans',y)
    for x in A[2][len(B[2]):]: print('  cd  ',x)
    n=len(A[1]); W=320; o=Image.new('RGB',(W*6,224*2*((n+5)//6)))
    for q,P in enumerate((A[1],B[1])):
        for i,(nom,im) in enumerate(P):
            if i<n: o.paste(Image.fromarray(im),(W*(i%6),224*(2*(i//6)+q)))
    o.save(f'test/res/p_{sc}.png'); print('  photos',[x[0] for x in A[1]])
