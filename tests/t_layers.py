"""Every DS room on the SNES against the DS's own files, tile by tile, in video memory (dslayers.py): t_layers.py [room:x:y ...]
t_truth.py compares the finished picture, where haze, shadow and figures lie over the tiles (twelve rooms agree there to 9-14 % only). Here both layers are read as they lie in the video memory: drawing, turning and colour number of each cell of 8x8.
Cells that differ must be tiles the game redraws (torches, belts, lamps) at the same place as on the DS, whose files hold one of their drawings only; how many of them show that very drawing within nine seconds is said too. Anything else is a fault.
At the end one cell is made wrong on purpose: the test must see it."""
import sys,ctypes as C;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *
from dslayers import FIELD,compare,entry,alike,same_slot,recoloured
A=[a for a in sys.argv[1:] if a.count(':')==2] or [a for a in open(ROOT/'work'/'entall.txt').read().split() if int(a.split(':')[0])>531]
e=Emu(ROOT/'build'/'rooms.sfc',ROOT/'work'/'seed08.srm');e.field();b=e.save();e.D.retro_get_memory_data.restype=C.c_void_p;V=(C.c_ubyte*65536).from_address(e.D.retro_get_memory_data(3));w=e.w
bad=[];n=cells=redrawn=seen=tinted=0;proof=None
for a in A:
    r,x,y=map(int,a.split(':'));e.load(b);e.warp(r,x,y,170);v=bytes(V);c=compare(r,w,v,FIELD);n+=1;cells+=sum(q[1] for q in c);left={(k,*cell) for k,q in enumerate(c) for cell in q[2]};first=len(left);cam=(w[0x1d0a],w[0x1d0e])
    now=set(left)
    for i in range(90 if now else 0):                                               # nine seconds, a look every six pictures
        e.run(6)
        if (w[0x1d0a],w[0x1d0e])!=cam:break                                           # a scene moves the camera: what was seen until then counts
        v=bytes(V);now={(k,*cell) for k,*cell in now if not alike(r,k,w,v,FIELD[k],c[k][4],c[k][3],cell)}
        if not now:break
    if (w[0x1d0a],w[0x1d0e])!=cam:e.load(b);e.warp(r,x,y,170);v=bytes(V)
    other=sorted((k,*cell) for k,*cell in now if not same_slot(r,k,w,v,FIELD[k],c[k][4],cell));near=[q for q in other if recoloured(r,q[0],w,v,FIELD[q[0]],c[q[0]][4],q[1:])];other=[q for q in other if q not in near];tinted+=len(near);redrawn+=first-len(other)-len(near);seen+=first-len(now)
    if other:bad.append((r,len(other)));print(f'  room {r} at {x},{y}: {len(other)} cells are not the DS\'s:',other[:14],'SNES tiles',sorted({"%03X"%(entry(v,FIELD[k],w,c[k][4],cell)[1]&0x3ff) for k,*cell in other})[:12],flush=True)
    if proof:continue
    if not first:                                                   # the counter-proof: one cell in the middle of the screen names the next tile
        for cell in ((15,13),(9,7),(22,18),(5,20)):
            q=bytearray(v);p=entry(v,FIELD[0],w,c[0][4],cell)[0];q[p]^=1;t=compare(r,w,bytes(q),FIELD)[0]
            if t[1]-t[0]==1:proof=(r,*cell);break
print('rooms',n,'cells',cells,'| redrawn in play, at the same place as on the DS',redrawn,', of these seen with the drawing of the DS file',seen,'| pieces in the nearest colour row',tinted,'| rooms with cells that are wrong',len(bad),'| counter-proof',proof or 'NOT SEEN')
ok=not bad and proof;print('PASS' if ok else 'FAIL',bad);sys.exit(not ok)
