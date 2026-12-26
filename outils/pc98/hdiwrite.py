"""Ecriture d'un fichier (taille variable) dans le FAT12 d'un HDI NP2 : alloue des clusters si besoin,
met a jour les 2 FAT et la taille dans l'entree de repertoire. Usage: hdiwrite.py HDI CHEMIN_FAT FICHIER_LOCAL
(emulateur ferme !)"""
import sys, os, struct
sys.path.insert(0, os.path.dirname(__file__))
from hdifs import Fat

def _dirent_offset(fs, path):
    parts = [p for p in path.replace("/", "\\").split("\\") if p]
    c = 0
    for i, part in enumerate(parts):
        # lire les entrees brutes du repertoire c avec leur offset
        if c == 0: spans = [(fs.root_off, fs.nroot * 32)]
        else: spans = [(fs.coff(k), fs.csz) for k in fs.chain(c)]
        found = None
        for off, ln in spans:
            for j in range(0, ln, 32):
                e = fs.d[off+j:off+j+32]
                if e[0] == 0: break
                if e[0] == 0xE5 or e[11] & 0x08: continue
                nm = e[:8].decode("cp932", "replace").rstrip(); ex = e[8:11].decode("cp932", "replace").rstrip()
                if (nm + ("." + ex if ex else "")).upper() == part.upper(): found = (off + j, struct.unpack_from("<H", e, 26)[0]); break
            if found: break
        if not found: raise FileNotFoundError(path)
        if i == len(parts) - 1: return found[0]
        c = found[1]

def write_file(hdi, path, data):
    fs = Fat(hdi); fs.d = bytearray(fs.d)
    assert not fs.fat16
    off_e = _dirent_offset(fs, path)
    first = struct.unpack_from("<H", fs.d, off_e + 26)[0]
    chain = fs.chain(first)
    need = -(-len(data) // fs.csz)
    maxc = (len(fs.d) - fs.data_off) // fs.csz + 2
    maxc = min(maxc, (fs.fatsz * fs.bps * 2) // 3)
    patches = []   # (offset, bytes)
    def setfat(c, v):
        for k in range(fs.nfat):
            base = fs.fat_off + k * fs.fatsz * fs.bps + c * 3 // 2
            cur = struct.unpack_from("<H", fs.d, base)[0]
            cur = ((cur & 0x000F) | (v << 4)) if c & 1 else ((cur & 0xF000) | v)
            struct.pack_into("<H", fs.d, base, cur); patches.append((base, bytes(fs.d[base:base+2])))
    if need > len(chain):
        free = [c for c in range(2, maxc) if fs.nxt(c) == 0 and c not in chain]
        add = free[:need - len(chain)]
        assert len(add) == need - len(chain), "plus assez de clusters libres"
        prev = chain[-1]
        for c in add: setfat(prev, c); prev = c
        setfat(prev, 0xFFF); chain += add
    elif need < len(chain):
        for c in chain[need:]: setfat(c, 0)
        setfat(chain[need-1], 0xFFF); chain = chain[:need]
    pad = data.ljust(need * fs.csz, b"\x00")
    for i, c in enumerate(chain): patches.append((fs.coff(c), pad[i*fs.csz:(i+1)*fs.csz]))
    struct.pack_into("<I", fs.d, off_e + 28, len(data)); patches.append((off_e + 28, struct.pack("<I", len(data))))
    with open(hdi, "r+b") as f:
        for o, b in patches: f.seek(o); f.write(b)
    return len(chain)

if __name__ == "__main__":
    n = write_file(sys.argv[1], sys.argv[2], open(sys.argv[3], "rb").read())
    print("ecrit,", n, "clusters")
