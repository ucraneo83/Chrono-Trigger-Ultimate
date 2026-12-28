"""New Game + from a finished save: the opening runs as ever, and the three ways into the Dimensional Vortex are open."""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *
import ctypes as C
bad=0
def check(ok,t):
    global bad;bad+=not ok;print('PASS' if ok else 'FAIL',t,flush=True)
s=bytearray((ROOT/'work'/'seed08.srm').read_bytes());s[0x1fe2]=0xff;p=ROOT/'work'/'ngplus.srm';p.write_bytes(s)          # a finished game is marked at $307FE2
e=Emu(ROOT/'build'/'rooms.sfc',p);w=e.w;e.run(410);e.tap('START');e.run(170);e.keep()
e.tap('UP',wait=20);e.tap('RIGHT',wait=20);e.keep();e.tap('A',wait=50);e.keep();e.tap('A',wait=60);e.keep()
e.run(60);check(w[0x101fb]==0x45 and w[0x101fa]==0,f'New Game + opens the Vortex: 7F01FA {w[0x101fa]:02X} 7F01FB {w[0x101fb]:02X}')
rooms=[]
for i in range(330):                                   # the opening, the name, Crono's room
    if e.room() not in rooms:rooms.append(e.room());e.keep()
    if e.room()==2:break
    e.run(20);e.tap('A' if i%3 else 'START',wait=8)
for _ in range(40):e.tap('A',wait=22)
e.keep();check(2 in rooms,f'the story starts: rooms {[hex(r) for r in rooms]}')
import worlds
for n,want in ((0,595),(2,661),(6,662)):
    x,y=[q for q in worlds.tables(worlds.dsfile('EventTable',n),8)[0] if q[2]==92][0][:2]
    e.warp(0x1f0+n,2*x+2*(n in(2,6)),2*y+2*(n in(2,6)),280);e.keep();e.tap('A',wait=200);r=e.room() if e.room()!=0x1c0 else 512+w[0x1016f];check(r==want,f'world {n}: the swirl leads to room {r}');e.keep()
e.sheet=e.sheet[:24];e.contact('ngplus',6);sys.exit(bad)
