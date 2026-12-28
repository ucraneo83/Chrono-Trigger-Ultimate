"""DS flags and the DS room byte live in event memory: save on the world map, reset, load, compare."""
import sys,ctypes as C;from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from emu import *
e=Emu(ROOT/'build'/'rooms.sfc',ROOT/'work'/'seed08.srm');w=e.w
def start():
    e.run(410);e.tap('START');e.run(170);e.tap('A');e.run(185)
    for _ in range(7):
        if e.room()==0x1f3:break
        e.tap('START');e.run(95);e.tap('A');e.run(80)
    assert e.room()==0x1f3;e.run(60)
start();spots=[*range(0x100,0x130),0x16f,*range(0x170,0x190)];before=[w[0x10000+i] for i in spots]
mark={i:(37*k+11)&255 or 1 for k,i in enumerate(spots)}
for i,v in mark.items():w[0x10000+i]=v
m=(C.c_ubyte*8192).from_address(e.D.retro_get_memory_data(0));old=bytes(m);e.keep()
e.tap('X',wait=120)
for _ in range(5):e.tap('RIGHT',wait=20)
e.keep();e.tap('A',wait=90);e.keep();e.tap('A',wait=90);e.keep();e.tap('A',wait=150);e.keep()
new=bytes(m);slots=[s for s in range(3) if new[s*0xa00:s*0xa00+0xa00]!=old[s*0xa00:s*0xa00+0xa00]];print('empty before the test:',not any(before),'| slots written',slots)
for i in mark:w[0x10000+i]=0
e.D.retro_reset();start();got=sum(w[0x10000+i]==v for i,v in mark.items());print('PASS' if slots and got==len(mark) else 'FAIL',f'{got} of {len(mark)} bytes back after reset and load');e.keep();e.contact('save',6)
