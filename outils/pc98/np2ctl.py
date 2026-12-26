"""Client du serveur de controle de l'emulateur NP2kai maison (np2kai-src\\src\\sdl\\ctlsrv.c).

Lancer l'emulateur : tools\\np2run.py (definit NP2_CTL_PORT).  Usage CLI :
    python tools\\np2ctl.py regs | text | mem 0xADDR LEN | memseg SEG OFF LEN | shot FICHIER.bmp
                          keydown HEX | keyup HEX | pause | resume | savestate | loadstate | quit
En module : from np2ctl import NP2 ; e = NP2() ; e.regs() ; e.mem(0x100, 16) ; e.text() ...
"""
import socket, sys, time

class NP2:
    def __init__(self, port=6200, host="127.0.0.1", timeout=15):
        self.s = socket.create_connection((host, port), timeout=timeout)
        self.f = self.s.makefile("rwb", buffering=0)
    def cmd(self, line):
        self.s.sendall((line + "\n").encode())
        buf = b""
        while not buf.endswith(b"\n"):
            d = self.s.recv(65536)
            if not d: raise ConnectionError("serveur ferme")
            buf += d
        r = buf.decode("latin-1").rstrip("\r\n")
        if r.startswith("err"): raise RuntimeError(r)
        return r[3:].strip()
    def ping(self): return self.cmd("ping")
    def regs(self):
        return {k: int(v, 16) for k, v in (p.split("=") for p in self.cmd("regs").split())}
    def mem(self, addr, n): return bytes.fromhex(self.cmd("mem %x %d" % (addr, n)))
    def memseg(self, seg, off, n): return bytes.fromhex(self.cmd("memseg %x %x %d" % (seg, off, n)))
    def lmem(self, lin, n):
        """lecture via la pagination (EMM386/V86 : les UMB ne sont pas a l'adresse physique) ; '??' = page absente -> None"""
        h = self.cmd("lmem %x %d" % (lin, n)); return bytes(int(h[i:i+2], 16) if h[i:i+2] != "??" else 0 for i in range(0, len(h), 2))
    def lmemseg(self, seg, off, n):
        h = self.cmd("lmemseg %x %x %d" % (seg, off, n)); return bytes(int(h[i:i+2], 16) if h[i:i+2] != "??" else 0 for i in range(0, len(h), 2))
    def cr(self): return {k: int(v, 16) for k, v in (p.split("=") for p in self.cmd("cr").split())}
    def text(self): return self.cmd("text").split("|")[:-1]
    def shot(self, path): return self.cmd("shot " + path)
    def key(self, code, hold=0.08):
        self.cmd("keydown %x" % code); time.sleep(hold); self.cmd("keyup %x" % code)
    def mouse_move(self, dx, dy): return self.cmd("mousemove %d %d" % (dx, dy))
    def mouse_button(self, b, down): return self.cmd("mousebtn %d %d" % (b, 1 if down else 0))
    def pause(self): return self.cmd("pause")
    def resume(self): return self.cmd("resume")
    def quit(self): return self.cmd("quit")

if __name__ == "__main__":
    e = NP2()
    a = sys.argv[1:]
    if a[0] == "regs": print(e.regs())
    elif a[0] == "text": print("\n".join(e.text()))
    elif a[0] == "mem": print(e.mem(int(a[1], 0), int(a[2])).hex(" "))
    elif a[0] == "memseg": print(e.memseg(int(a[1], 0), int(a[2], 0), int(a[3])).hex(" "))
    else: print(e.cmd(" ".join(a)))
