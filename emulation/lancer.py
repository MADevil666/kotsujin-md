"""lancer.py [port] : lance l'original dans np2kai (serveur de controle local, voir outils/pc98/np2ctl.py). Affiche le PID.
En module : p,e = demarre(port) ; e.shot('x.bmp'), e.key(0x1c), e.memseg(...). Ne ferme que le processus lance ici."""
import os,sys,subprocess,time,shutil,re
ICI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(ICI,'..','outils','pc98'))
from np2ctl import NP2
NP=os.path.abspath(os.path.join(ICI,'..','outils','np2kai'))
def demarre(port=6240,mult=27,disque='kotsujin.hdi'):
    run=os.path.join(ICI,f'run{port}'); os.makedirs(run,exist_ok=True); h=os.path.join(run,'disque.hdi'); shutil.copy(os.path.join(ICI,disque),h)
    for n in os.listdir(NP):
        s=os.path.join(NP,n); c=os.path.join(run,n)
        if os.path.isfile(s) and n.split('.')[-1] in('ROM','wav','dll','exe') and not os.path.exists(c): os.link(s,c)
    t=open(os.path.join(NP,'np21kai.cfg')).read()
    t=re.sub(r'(?m)^HDD1FILE=.*',lambda m:'HDD1FILE='+h,t); t=re.sub(r'(?m)^clk_mult=.*',f'clk_mult={mult}',t)
    open(os.path.join(run,'np21kai.cfg'),'w').write(t)
    env=dict(os.environ,HOME=ICI.replace('\\','/')+'/home',NP2_CTL_PORT=str(port),SDL_AUDIODRIVER='dummy')
    p=subprocess.Popen([os.path.join(run,'sdlnp21kai_sdl2.exe')],cwd=run,env=env,stderr=open(os.path.join(run,'err.txt'),'w'),stdout=subprocess.DEVNULL)
    for _ in range(50):
        try: return p,NP2(port)
        except OSError: time.sleep(.2)
    p.kill(); raise SystemExit('pas de reponse')
if __name__=='__main__': p,e=demarre(int(sys.argv[1]) if len(sys.argv)>1 else 6240); print('PID',p.pid)
