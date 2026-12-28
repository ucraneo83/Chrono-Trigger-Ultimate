"""Load every DS room that is in the ROM: right room, its own script in memory, picture lit, still alive after walking.
t_all.py [room:x:y ...]   Rooms not in the ROM carry room 628's record as a stand-in; they are reported, never passed."""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from roms import ds_event,ds_room
from emu import *
src=(ROOT/'build'/'rooms.sfc').read_bytes();T=0x7A5300;N=157           # tables: records 14 bytes, map and script pointers 3 bytes
def row(r):
    k=r-512;a=src[T+14*k:T+14*k+4]+src[T+14*k+10:T+14*k+14];m=T+14*N+3*k;s=m+3*N;return a+src[m:m+3]+src[s:s+3]
here={r for r in range(512,512+N) if r==628 or row(r)!=row(628)}
ask=sys.argv[1:] or open(ROOT/'work'/'entall.txt').read().split()
absent=[int(a.split(':')[0]) for a in ask if int(a.split(':')[0]) not in here];ask=[a for a in ask if int(a.split(':')[0]) in here]
e=Emu(ROOT/'build'/'rooms.sfc',ROOT/'work'/'seed08.srm');e.field();w=e.w;b=e.save();bad=[]
for a in ask:
    r,x,y=map(int,a.split(':'));e.load(b);e.warp(r,x,y,60);early=w[0x12000];e.run(90);ok=e.room()==0x1c0 and w[0x1016f]==r-512
    battle=0<(w[0x5e30]|w[0x5e31]<<8)<=999 and w[0xaf0d]!=0xff             # a script may start a fight at once (642); a fight reuses the script's memory
    n=ds_event(ds_room(r)[1] if isinstance(ds_room(r),tuple) else int.from_bytes(ds_room(r)[8:10],'little'))[0];own=battle or w[0x12000]==n or early==n
    for more in (0,60,60,90):                                          # some rooms fade in slowly (580 takes 240 frames)
        if more:e.run(more)
        lit=sum(max(q[i:i+3])>=40 for q in e.rgb()[2] for i in range(0,len(q),3))
        if lit>1500:break
    e.keep()
    for k in ('UP','RIGHT','DOWN','LEFT'):e.run(10,k)
    alive=e.room()<0x1f0 and w[0x12000]>0
    why=[t for t,c in (('wrong room',ok),(f'script has {w[0x12000]} objects, DS {n}',own),(f'dark, {lit} lit pixels',lit>(1500 if r!=593 else 300)),('dead',alive)) if not c]
    if why:bad.append((r,why))
print('rooms in the ROM',len(here),'| tested',len(ask),'| without an entry',sorted(here-{int(a.split(":")[0]) for a in ask}),'| asked but not in the ROM',len(absent));print('FAIL' if bad else 'PASS',bad);e.contact('all',8);sys.exit(bool(bad))
