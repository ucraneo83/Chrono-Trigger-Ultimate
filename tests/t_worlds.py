"""The DS's new entrances on the world maps: flags off = not there, flags on = there and leading to the right DS room. Makes a picture."""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *
W=[(0,0x1e,0x10,595,'1000 A.D., Vortex'),(1,0x39,0x0d,654,'600 A.D., Sanctum'),(2,0x46,0x29,661,'2300 A.D., Vortex'),(3,0x42,0x0d,653,'65,000,000 B.C., Sanctum'),(6,0x4b,0x17,662,'world 6, Vortex')]
e=Emu(ROOT/'build'/'rooms.sfc',ROOT/'work'/'seed08.srm');e.field();w=e.w;b=e.save();bad=0
for n,x,y,room,name in W:
    for flags in (0,0xff):                                      # 7F01FA: scene pending, 7F01FB: open; the map counts in half pieces
        e.load(b);w[0x10000]=0xd4 if n!=6 else 0xc8;w[0x101fa]=0;w[0x101fb]=flags;e.warp(0x1f0+n,2*x+2*(n in(2,6)),2*y+2*(n in(2,6)),260);e.keep();at=e.room()
        for k in ('A','UP','A','DOWN','A','LEFT','A','RIGHT','A'):
            e.tap(k,wait=30)
            if e.room()<0x1f0:break
        e.run(170);e.keep();got=w[0x1016f]+512 if e.room()==0x1c0 else hex(e.room());ok=got==room if flags else got!=room;bad+=not ok
        print('PASS' if ok else 'FAIL',name,'flags',hex(flags),'world',hex(at),'-> room',got,flush=True)
e.contact('worlds',4);sys.exit(bad)
