"""dis86.py : desassemble COTSUJIN.COM (16 bits, origine 0100h) -> desassemblage/cotsujin.asm
Descente recursive depuis l'entree, puis reprise lineaire des trous vraisemblables ; references croisees."""
import capstone, sys, os, collections
ICI=os.path.dirname(os.path.abspath(__file__))
SRC=os.path.join(ICI,'..','sourcepc98',sys.argv[1] if len(sys.argv)>1 else 'COTSUJIN.COM')
d=open(SRC,'rb').read(); ORG=0x100
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_16); md.detail=False
ins={}; xref=collections.defaultdict(set); fonctions=set()
def suit(depart):
    pile=[depart]
    while pile:
        a=pile.pop()
        while ORG<=a<ORG+len(d) and a not in ins:
            i=next(md.disasm(d[a-ORG:a-ORG+16],a,1),None)
            if i is None: break
            ins[a]=(i.size,i.mnemonic,i.op_str,i.bytes)
            m,o=i.mnemonic,i.op_str
            if (m[0]=='j' or m in('call','loop','loope','loopne')) and o.startswith('0x'):
                t=int(o,16)&0xffff; xref[t].add(a); pile.append(t)
                if m=='call': fonctions.add(t)
            if m in('jmp','ret','retf','iret','ljmp'): break
            a+=i.size
suit(ORG)
# tables de sauts : (adresse, nombre) ; entrees hors du code ignorees
TABLES=[(0x4C34,0x4C),(0x3558,16),(0x42C4,8),(0x1DE3,7),(0x1DF1,4),(0x1DF9,4),(0x1E01,3),(0x20D7,6),(0xAE12,8),(0xAE22,8)] if 'COTSUJIN' in SRC else []
import re
def tables():
    for a,(s,m,o,b) in list(ins.items()):
        if m in('jmp','call') and '[' in o and ('bx' in o or 'di' in o or 'si' in o):
            k=re.search(r'([+-]) (0x[0-9a-f]+)\]',o)
            if k: yield a,(int(k[2],16) if k[1]=='+' else -int(k[2],16))&0xffff
vues=set()
POINTEURS=[0x21CF,0x27D2,0x25E3,0x20A6,0x270C,0x21C1,0x2313] if 'COTSUJIN' in SRC else []  # adresses empilees ou rangees en variable
def entree(t,a):
    if ORG<t<ORG+len(d) and any(d[t-ORG:t-ORG+4]): xref[t].add(a); suit(t)
for t in POINTEURS: suit(t)
for t,n in TABLES:
    vues.add(t)
    for i in range(n): entree(int.from_bytes(d[t-ORG+2*i:t-ORG+2*i+2],'little'),t)
if __name__=='__main__':
    print('sauts par table :',[('%04x'%a,'%04x'%t) for a,t in tables()])
    n=sum(v[0] for v in ins.values()); print('octets de code suivis :',n,'/',len(d),'fonctions',len(fonctions))
    os.makedirs(os.path.join(ICI,'desassemblage'),exist_ok=True)
    nom=os.path.basename(SRC).split('.')[0].lower()
    with open(os.path.join(ICI,'desassemblage',nom+'.asm'),'w',encoding='utf8') as f:
        a=ORG
        while a<ORG+len(d):
            if a in xref: f.write(f"\n{'F' if a in fonctions else 'L'}_{a:04x}:   ; <- {' '.join('%04x'%x for x in sorted(xref[a])[:12])}\n")
            if a in ins:
                s,m,o,b=ins[a]; f.write(f"  {a:04x}  {b.hex():<16} {m} {o}\n"); a+=s
            else:
                b=a
                while b<ORG+len(d) and b not in ins and b-a<16 and (b==a or b not in xref): b+=1
                if not any(d[a-ORG:b-ORG]):
                    while b<ORG+len(d) and b not in ins and b not in xref and d[b-ORG]==0: b+=1
                    if b-a>16: f.write(f"  {a:04x}  db {b-a} zeros\n"); a=b; continue
                z=d[a-ORG:b-ORG]; f.write(f"  {a:04x}  db {z.hex(' '):<48} |{''.join(chr(c) if 32<=c<127 else '.' for c in z)}|\n"); a=b
