"""Lecteur FAT16 minimal pour HDI Neko Project (ou image brute).
Usage: hdifs.py HDI ls [CHEMIN]            liste un repertoire (ex: \\PNAUTS)
       hdifs.py HDI find OFFSET            quel fichier contient cet offset
       hdifs.py HDI get CHEMIN SORTIE      extrait un fichier"""
import sys, struct

class Fat:
    def __init__(self, path):
        self.f = open(path, "rb"); self.d = self.f.read()
        hs = struct.unpack_from("<I", self.d, 8)[0] if self.d[:4] == b"\0\0\0\0" or True else 0
        self.base = None
        for o in range(0x1000, 0x80000, 0x100):
            b = self.d[o:o+0x40]
            if len(b) < 0x40: break
            bps = struct.unpack_from("<H", b, 11)[0]
            spc, res, nfat, nroot, tot16, media = b[13], struct.unpack_from("<H", b, 14)[0], b[16], struct.unpack_from("<H", b, 17)[0], struct.unpack_from("<H", b, 19)[0], b[21]
            if bps in (256, 512, 1024, 2048) and spc in (1, 2, 4, 8, 16, 32) and nfat in (1, 2) and media in (0xF0, 0xF8) and 0 < res < 16 and nroot in (64, 112, 128, 192, 224, 256, 512, 768, 1024, 1280):
                self.base = o; break
        assert self.base is not None, "partition FAT introuvable"
        b = self.d[self.base:]
        self.bps = struct.unpack_from("<H", b, 11)[0]; self.spc = b[13]; self.res = struct.unpack_from("<H", b, 14)[0]
        self.nfat = b[16]; self.nroot = struct.unpack_from("<H", b, 17)[0]
        tot = struct.unpack_from("<H", b, 19)[0] or struct.unpack_from("<I", b, 32)[0]
        self.fatsz = struct.unpack_from("<H", b, 22)[0]
        self.fat_off = self.base + self.res * self.bps
        self.root_off = self.fat_off + self.nfat * self.fatsz * self.bps
        self.data_off = self.root_off + self.nroot * 32
        self.csz = self.spc * self.bps
        self.fat16 = ((tot - (self.data_off - self.base) // self.bps) // self.spc) >= 4085
    def nxt(self, c):
        if self.fat16: return struct.unpack_from("<H", self.d, self.fat_off + c * 2)[0]
        v = struct.unpack_from("<H", self.d, self.fat_off + c * 3 // 2)[0]
        return (v >> 4) if c & 1 else (v & 0xFFF)
    def eoc(self, c): return c >= (0xFFF8 if self.fat16 else 0xFF8) or c < 2
    def chain(self, c):
        out = []
        while not self.eoc(c) and len(out) < 100000:
            out.append(c); c = self.nxt(c)
        return out
    def coff(self, c): return self.data_off + (c - 2) * self.csz
    def entries(self, c):
        raw = b""
        if c == 0: raw = self.d[self.root_off:self.root_off + self.nroot * 32]
        else:
            for k in self.chain(c): raw += self.d[self.coff(k):self.coff(k) + self.csz]
        for i in range(0, len(raw), 32):
            e = raw[i:i+32]
            if e[0] == 0: break
            if e[0] == 0xE5 or e[11] & 0x08: continue
            nm = e[:8].decode("cp932", "replace").rstrip(); ex = e[8:11].decode("cp932", "replace").rstrip()
            yield (nm + ("." + ex if ex else ""), e[11], struct.unpack_from("<H", e, 26)[0], struct.unpack_from("<I", e, 28)[0])
    def lookup(self, path):
        c = 0; ent = None
        for part in [p for p in path.replace("/", "\\").split("\\") if p]:
            ent = next((e for e in self.entries(c) if e[0].upper() == part.upper()), None)
            if not ent: raise FileNotFoundError(path)
            c = ent[2]
        return c, ent
    def walk(self, c=0, pre=""):
        for e in self.entries(c):
            if e[0] in (".", ".."): continue
            if e[1] & 0x10: yield from self.walk(e[2], pre + e[0] + "\\")
            else: yield (pre + e[0], e)
    def read(self, e):
        out = b"".join(self.d[self.coff(k):self.coff(k) + self.csz] for k in self.chain(e[2]))
        return out[:e[3]]

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    fs = Fat(sys.argv[1]); cmd = sys.argv[2]
    if cmd == "ls":
        c = fs.lookup(sys.argv[3])[0] if len(sys.argv) > 3 else 0
        for e in fs.entries(c): print(("<DIR> " if e[1] & 0x10 else "      ") + "%-14s %10d  clu %d" % (e[0], e[3], e[2]))
    elif cmd == "find":
        off = int(sys.argv[3], 0)
        for p, e in fs.walk():
            for k in fs.chain(e[2]):
                if fs.coff(k) <= off < fs.coff(k) + fs.csz: print(p, "cluster", k, "offset dans fichier", fs.chain(e[2]).index(k) * fs.csz + off - fs.coff(k))
    elif cmd == "get":
        c, e = fs.lookup(sys.argv[3]); open(sys.argv[4], "wb").write(fs.read(e)); print("ok", e[3])
    print("(base %#x bps %d spc %d fat16 %s)" % (fs.base, fs.bps, fs.spc, fs.fat16), file=sys.stderr)

