"""Place names on the world maps, the DS's: the widest ones whole, and the Epoch's shadow back after a name has gone (pictures)."""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *
import ctypes as C,worlds,foes
from roms import SNES,unlz
N=foes.msgs('w_map');e=Emu(ROOT/'build'/'rooms.sfc',ROOT/'work'/'seed08.srm');e.field();w=e.w;b=e.save();bad=0
e.D.retro_get_memory_data.restype=C.c_void_p;V=(C.c_ubyte*65536).from_address(e.D.retro_get_memory_data(3))
z=unlz(int.from_bytes(SNES[0x6fdf0+21:0x6fdf0+24],'little')&0x3fffff);oval=z[32*0x6c:32*0x70],z[32*0x7c:32*0x80]
def shown():return [w[0x700+4*i] for i in range(128) if w[0x702+4*i]>=0xe0 and w[0x703+4*i]&1 and w[0x701+4*i]<0xe0 and w[0x703+4*i]&0x30==0x30]
def find(n,k):
    for x,y in [q[:2] for q in worlds.tables(worlds.dsfile('EventTable',n),8)[0] if q[2]==k][:2]:
        for dx,dy in ((0,0),(1,0),(1,1),(2,2),(2,3),(2,-1),(3,-1),(0,1),(1,2),(-1,0),(3,3)):
            e.load(b);w[0x10000]=0xd4;w[0x101fa]=0;w[0x101fb]=0xff
            for i in range(0x100,0x120):w[0x10000+i]=0xff
            e.warp(0x1f0+n,2*x+dx,2*y+dy,250)
            if len(shown())>=6:return True
for n,k in ((3,52),(0,92),(1,91),(3,51),(2,45),(1,25),(6,92),(0,17)):
    ok=find(n,k);e.keep();p=len(shown());bad+=not ok;print('PASS' if ok and p==8 else 'FAIL',f'world {n} {N[k]}: {p} pieces')
    if n==0:
        for d in ('DOWN','LEFT','RIGHT','UP'):
            e.run(24,d)
            if not shown():break
        e.run(20);o=(bytes(V[0x3d80:0x3e00]),bytes(V[0x3f80:0x4000]))==oval;bad+=not o;print('PASS' if o else 'FAIL','   the ovals are back after it')
e.contact('places',5);sys.exit(bad)
