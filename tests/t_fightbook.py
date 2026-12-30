"""Which fights of the DS rooms the script runs have really fought. No emulator; after tests/story.py (its fights are noted in work/play/fights.txt).
A list to read, not a pass or fail: many commands of a room are the same fight on several ways, some can only come up by chance, and some are shut off by the DS's own scripts (tests/t_scenes.py, OFF)."""
import sys,collections;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'src'/'dsport')];sys.argv=['x']
from roms import *;import events
rom=(R/'build'/'rooms.sfc').read_bytes();at24=lambda a:(lambda q:q-0xc00000 if q>=0xc00000 else q)(int.from_bytes(rom[a:a+3],'little'));NEW=at24(at24(0x56e5)+13)+0xc00      # as in t_texts.py
seen=collections.defaultdict(set);book=R/'work'/'play'/'fights.txt'
if not book.exists():print('SKIP no book of fights yet: run tests/story.py first');sys.exit(0)
for l in book.read_text().splitlines():
    a=l.split()
    if a and any(x!='00' for x in a[1:]):seen[int(a[0])].add(' '.join(a[1:]))
have=[]
for r in range(532,669):
    try:_,_,c,at=events.parse(bytes(unlz(at24(NEW+3*(r-512)),rom)),events.snes_len)
    except Exception:continue
    k=sum(c[p]==0xd8 for p in at)
    if k:have.append((r,k))
no=[(r,k) for r,k in have if r not in seen]
print('rooms with a fight',len(have),'| fought in',len(have)-len(no),'| not yet (room, fight commands)',no)
