"""Walk off the bottom of DS room 628. The converted script picks the next room from the DS's saved flags."""
import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from emu import *
e=Emu(ROOT/'build'/'rooms.sfc',ROOT/'work'/'seed08.srm');e.field();w=e.w;b=e.save();bad=0
for flag,want in ((1,629),(0,662)):
    e.load(b);w[0x10120]=flag;e.warp(628,20,44,170);start=512+w[0x1016f]
    e.run(240,'DOWN');e.run(200);n=512+w[0x1016f] if e.room()==0x1c0 else e.room();ok=start==628 and n==want;bad+=not ok
    print('PASS' if ok else 'FAIL',f'flag byte {flag}: 628 -> {n}, expected {want}')
sys.exit(bad)
