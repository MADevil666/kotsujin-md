"""relever.py K [SECONDES [FM]] : partition K (0 a 14, version 86, ou FM : la carte simple, 3 FM + 3 SSG, journaux/fmK.npz) -> son/journaux/K.npz : (battement, registre, valeur) de toutes les ecritures du vrai NAX, valeur du timer A"""
import sys,time; import numpy as np; from nax import *
k=int(sys.argv[1]); S=float(sys.argv[2]) if len(sys.argv)>2 else 330; t=time.time(); n=NAX(); V=sys.argv[3].upper() if len(sys.argv)>3 else '86'; n.joue('game/CO2_%s.%03d'%(V,k)); os.makedirs('journaux',exist_ok=True); ta=set()
try:
    while n.t<S and time.time()-t<520: n.irq(); ta.add(n.reg[0x24]<<2|n.reg[0x25]&3)
except SystemExit as e: print(e)
np.savez_compressed('journaux/%s%02d.npz'%('' if V=='86' else V.lower(),k),a=np.array([(b,r,v) for _,b,r,v in n.log],np.int32),ta=sorted(ta),n=n.bat); print(k,'%.0f s, %d battements, timer A %s, %.0f s de calcul'%(n.t,n.bat,sorted(ta),time.time()-t))
