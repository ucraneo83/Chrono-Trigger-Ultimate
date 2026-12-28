"""The original's own rooms with the DS's scripts: does every room load and go on, as it does in the original? t_rooms.py <from> <to> [story value]
A stopped game shows one plain colour and its clock stands still."""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *
from roms import ROOMS,SNES,word
lo,hi=int(sys.argv[1],0),int(sys.argv[2],0);story=int(sys.argv[3],0) if len(sys.argv)>3 else None
way={}
for r in ROOMS:
    a,b=word(0x250000+2*r),word(0x250002+2*r)
    for p in range(a,b,7):
        q=SNES[0x250000+p:0x250000+p+7];d=q[3]|(q[4]&1)<<8
        if d<0x1f0 and d!=r:way.setdefault(d,(q[5],q[6]))
def look(rom):
    e=Emu(rom,ROOT/'work'/'seed08.srm');e.field();w=e.w;s=e.save();out={}
    for r in ROOMS:
        if not lo<=r<hi:continue
        e.load(s)
        if story is not None:w[0x10000]=story
        e.warp(r,*way.get(r,(8,8)),170);t=bytes(w[0x400:0x402]);e.run(70);p=e.rgb()[2];alive=bytes(w[0x400:0x402])!=t;plain=len({p[y][x:x+3] for y in range(4,220,12) for x in range(0,760,30)})==1
        out[r]=(e.room(),alive,plain and p[100][:3]!=b'\0\0\0',p)
        if not alive or out[r][2]:e.keep()
    return out,e
b,_=look(ROOT/'originals'/'Chrono Trigger (USA).sfc');a,e=look(ROOT/'build'/'rooms.sfc')
bad=[(hex(r),'stands still' if not a[r][1] else 'plain colour') for r in a if (b[r][1] and not a[r][1]) or (a[r][2] and not b[r][2])];other=[(hex(r),hex(a[r][0]),hex(b[r][0])) for r in a if a[r][0]!=b[r][0]]
print('PASS' if not bad else 'FAIL','rooms',len(a),'stopped',bad,'| in the original too',[hex(r) for r in b if not b[r][1]],'| led elsewhere (ours, original)',other)
if getattr(e,'sheet',None):e.contact('t_rooms',6)
sys.exit(bool(bad))
