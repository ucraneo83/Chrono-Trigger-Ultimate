"""Commands that copy a piece of a room's map to another place (E4, E5) in the rooms both games have. Our rooms use the original's maps; the DS keeps some pieces elsewhere in its own.
Every copy must be one the original's script has too, or take tiles that are the same in both maps; otherwise wrong tiles appear (until build 5: the rock that Frog splits, the pits in
Magus's castle, the kitchen of 600 A.D. and others). No emulator: t_copies.py [rom]"""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'src'/'dsport')];a=sys.argv[1:];sys.argv=['x']
from roms import *;import events,maps
rom=(R/(a[0] if a else 'build/rooms.sfc')).read_bytes()
def copies(rm,r):
    i=event_id(r);p=int.from_bytes(rm[0x3cf9f0+3*i:0x3cf9f3+3*i],'little');s=events.parse(bytes(unlz(p&0x3fffff if p>=0xc00000 else p,rm)),events.snes_len);return [bytes(s[2][p:p+s[3][p]]) for p in sorted(s[3]) if s[2][p] in(0xe4,0xe5)]
def piece(m,x1,y1,x2,y2,f):
    _,D,L,C=m;o=[]
    for bit,(w,h),l in zip((1,2,4),D,L):o.append([l[(y%h)*w+x%w] for y in range(y1,y2+1) for x in range(x1,x2+1)] if f&bit else None)
    w,h=D[0];o.append([bytes(C[(y%h)*w+x%w]) for y in range(y1,y2+1) for x in range(x1,x2+1)] if f&0x38 else None);return o
n=0;bad=[];seen=set()
for r in range(0x1f0):
    try:A,B=copies(SNES,r),copies(rom,r)
    except Exception:continue
    old={};n+=len(B)
    for c in A:old[c[1:5]]=old.get(c[1:5],0)|c[7]                                      # pieces the original's script takes, and which layers
    for c in B:
        if c[1:5] in old and not c[7]&~old[c[1:5]]:continue
        k=(event_id(r),c)
        if k in seen:continue
        seen.add(k);x=piece(maps.decode(maps.smap(word(0x360004+14*r))),*c[1:5],c[7]);y=piece(maps.decode(maps.dmap(int.from_bytes(ds_room(r)[8:10],'little'))),*c[1:5],c[7])
        if x!=y:bad.append((hex(r),c.hex(' '),[sum(p!=q for p,q in zip(u,v)) if u else 0 for u,v in zip(x,y)]))
for x in bad:print('BAD ',*x)
print('PASS' if not bad and n>400 else 'FAIL','copies',n,'not the original\'s own',len(seen),'with other tiles',len(bad));sys.exit(bool(bad) or n<=400)
