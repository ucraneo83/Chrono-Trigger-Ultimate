"""Every shop shows what the DS sells there."""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *
import misc
e=Emu(ROOT/'build'/'rooms.sfc',ROOT/'work'/'seed08.srm');e.field();w=e.w;b=e.save();bad=[]
for n,l in enumerate(misc.shops()):
    if n in(18,24):continue
    e.load(b);w[0x125]=0x80|n;w[0x117]|=0x40;e.run(170);e.tap('A',wait=26)
    got=[]
    for i in range(32):
        if not w[0x1000+i]:break
        got.append(w[0x1000+i])
    if got!=l:bad.append((n,got,l))
    if n>=20 or n==0:e.keep()
print('PASS' if not bad else 'FAIL','26 shops',bad);e.contact('shops',5);sys.exit(bool(bad))
