"""vue.py DEBUT FIN : desassemblage condense (un bloc par ligne)"""
import sys,re,os
a,b=(int(x,16) for x in sys.argv[1:3]); o=[];db=0
for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'desassemblage','cotsujin.asm'),encoding='utf8'):
    m=re.match(r'^[LF]_([0-9a-f]{4}):',l)
    if m:
        if a<=int(m[1],16)<b: o.append(('\n**' if l[0]=='F' else '\n')+m[1]+': ')
        continue
    m=re.match(r'^  ([0-9a-f]{4})  (\S+)\s+(.*)$',l)
    if not m or not a<=int(m[1],16)<b: continue
    if m[2]=='db': o.append(f"\n db {m[1]} "+re.sub(r'\s*\|.*','',m[3])); db=1; continue
    if db: o.append(f'\n{m[1]}: '); db=0
    t=m[0][25:].strip(); t=re.sub(r'word ptr |ss:|cs:(?=\[)','',t); t=t.replace('byte ptr ','b').replace('dword ptr ','d').replace('0xffff','0x') if re.match(r'(call|jmp|j\w+) 0xffff',t) else re.sub(r'word ptr |ss:|cs:(?=\[)','',t).replace('byte ptr ','b')
    o.append(t.replace(', ',',').replace('0x','')+'; ')
print(''.join(o))
