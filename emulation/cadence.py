"""cadence.py [port] : mesure la cadence de l'original dans np2kai : balayages (16F0) et images de jeu (1680) par seconde d'horloge du processeur, pendant la demo"""
import sys,time,struct,re
from lancer import demarre
p,e=demarre(int(sys.argv[1]) if len(sys.argv)>1 else 6251)
def releve():
    e.pause(); r=e.cmd('clock'); q=dict(re.findall(r'(\w+)=(\d+)',r)); b=e.lmemseg(cs,0x1680,4)+e.lmemseg(cs,0x167E,2)+e.lmemseg(cs,0x16F0,2)+e.lmemseg(cs,0x1702,2); e.resume()
    im,av,pas,bal,pos=struct.unpack('<5H',b); return int(q['clock']),int(q['realclock']),im,pas,bal,pos
try:
    e.cmd('nowait 1'); cs=None; t=time.time()
    while cs is None and time.time()-t<25:
        time.sleep(.02); c=e.regs()['cs']
        if e.lmemseg(c,0x100,8)==bytes.fromhex('0e17bc52ff8bdcc1'): cs=c
    print('CS %04x'%cs); L=[]; t=time.time()
    while time.time()-t<45: L.append(releve()); time.sleep(.1)
    # suites ou les deux compteurs avancent sans remise a zero
    S=[]; d=0
    for i in range(1,len(L)+1):
        if i==len(L) or L[i][4]<=L[i-1][4] or L[i][2]<=L[i-1][2]:
            if i-d>5: S.append((L[d],L[i-1]))
            d=i
    for a,b in S:
        s=((b[0]-a[0])%2**32)/a[1]; print(f'pas {b[3]} positions {a[5]}-{b[5]} : {s:.2f} s, {b[4]-a[4]} balayages = {(b[4]-a[4])/s:.3f} Hz, {b[2]-a[2]} images = {(b[2]-a[2])/s:.3f} par seconde')
    if not S: print(L[::20])
finally: p.kill()
