"""The whirls over the new entrances: the DS's colours on the five maps, and a whole yellow middle in the scenes that open the Vortex."""
import sys,collections;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *
import dsobj
C=dsobj.colours('WorldMap/WorldObjPlt_0008.NCLR')[:16];bad=0
def check(ok,t):
    global bad;bad+=not ok;print('PASS' if ok else 'FAIL',t,flush=True)
e=Emu(R/(sys.argv[1] if len(sys.argv)>1 else 'build/rooms.sfc'),R/'work'/'seed08.srm');e.field();w=e.w;b=e.save();word=lambda a:(w[a]|w[a+1]<<8)&0x7fff
for n,row,first,own in ((0,6,8,range(8,16)),(2,6,8,range(8,16)),(6,6,8,range(8,16)),(1,6,9,range(1,8)),(3,3,9,range(1,8))):
    e.load(b);w[0x101fb]=0xff;e.warp(0x1f0+n,40,40,260);got=[word(0x18d00+32*row+2*(first+i)) for i in range(len(own))]
    check(got==[C[i]&0x7fff for i in own],f'map {n}: the eight colours in sprite row {row}')
e.load(b);w[0x10182]=0x84;e.run(40);e.run(4,'A');check(e.skip_roll(),'the staff roll comes before them, START ends it');seen=collections.defaultdict(list)
for i in range(1400):
    e.run(1);r=e.room()
    if r not in(0x1f0,0x1f2,0x1f6):continue
    wd,h,q=e.rgb();k=collections.Counter(tuple(c>>3 for c in q[y][3*x:3*x+3]) for y in range(105,145) for x in range(108,150));seen[r].append((k[(31,31,10)],k[(15,15,5)]))
for r in (0x1f0,0x1f2,0x1f6):
    L=seen[r];runs=[[]]                                              # the longest stretch with yellow in it; the scene fades out after it
    for v in L:
        if v[0]:runs[-1].append(v)
        elif runs[-1]:runs.append([])
    tail=max(runs,key=len)[-60:]
    check(len(tail)==60 and all(v==(4,0) for v in tail),f'scene {r:X}: yellow middle whole in the last {len(tail)} pictures')
sys.exit(bad)
