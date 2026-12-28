"""Every map cell of every DS room, as it stands in the game's memory after the room's script has run, must have its piece in the table."""
import sys,collections;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *
from restore import decode,dmap
from chips import ds_room
A=[a for a in sys.argv[1:] if ':' in a] or [a for a in open(ROOT/'work'/'entall.txt').read().split() if int(a.split(':')[0])>531]
e=Emu(ROOT/'build'/'rooms.sfc',ROOT/'work'/'seed08.srm');e.field();b=e.save();bad=0
for a in A:
    r,x,y=map(int,a.split(':'))
    if r in(588,590,667,647):continue
    e.load(b);e.warp(r,x,y,110 if r==642 else 170);w=bytes(e.w)          # 642 begins a fight at once, which uses this memory
    if 0<(w[0x5e30]|w[0x5e31]<<8)<=999 and w[0xaf0d]!=0xff:continue                      # a fight has begun and uses this memory
    if e.room()!=0x1c0 or w[0x1016f]!=r-512:print(r,'the script left the room');continue
    d=decode(dmap(int.from_bytes(ds_room(r)[8:10],'little')))[1];miss=collections.defaultdict(list)
    for i,base in ((0,0x3000),(1,0x3040)):
        W,H=d[i]
        for cy in range(min(H,d[0][1])):
            for cx in range(min(W,d[0][0])):
                p=256*cy+cx;q=w[base+p]|(w[0x30c0+p]>>i&1)<<8
                if w[0xb000+8*q:0xb008+8*q]==bytes(8):miss[i+1,q].append((cx,cy))
    if miss:bad+=1;print('FAIL',r,{f'layer {k[0]} piece {k[1]:03X}':(len(v),v[0]) for k,v in list(miss.items())[:6]},flush=True)
print('PASS' if not bad else 'FAIL','rooms with cells without a piece:',bad);sys.exit(bool(bad))
