"""Every way between rooms leads where the DS's does: exits, room changes in the scripts, places and scripts of the world maps; read from the ROM, no emulator. t_doors.py [rom]
A number under 200 must be the same room; a DS room (200 and up) has number 1C0 with its own byte, or a stand-in on the maps, and a stand-in must be a number nobody else uses.
(The way into the Black Omen, 1C1, led to the Vortex in builds 1 to 6: its number had been taken for a free one.)"""
import sys,collections;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
rom=(R/(sys.argv[1] if len(sys.argv)>1 else 'build/rooms.sfc')).read_bytes();sys.argv=sys.argv[:1]
from roms import *;from events import parse,ds_len,snes_len
import play,worlds
bad=[];n=0;said=collections.defaultdict(set)
u=lambda p,k=3:int.from_bytes(rom[p:p+k],'little');off=lambda a:a&0x3fffff if a>=0xc00000 else a
def say(t):
    bad.append(t);print('FAIL',t,flush=True)
# the stand-ins: in the ROM's own table (before 2026-12-29: eight bytes for 1C1-1C8)
stand={};names=[r for r in [595,654,661,653,662]]
key=bytes(r-512 for r in names)
k=rom.find(key+bytes(3))
if k>=0:stand={0x1c1+i:r for i,r in enumerate(names)}
else:
    want=bytearray(b'\xff'*16)
    for q,r in zip(SPARE[1:],names):want[q-0x1c0]=r-512
    k=rom.find(bytes(want));assert k>=0,'the table of stand-ins is not in the ROM';stand={q:r for q,r in zip(SPARE[1:],names)}
real=set()                                                                         # numbers the DS game itself leads to
scripts={}
for r in range(0x1f0):
    for e in play.exits(r):real.add(e[4])
    try:_,_,c,at=parse(ds_event(int.from_bytes(ds_room(r)[12:14],'little')),ds_len)
    except Exception:continue
    scripts[r]=[(c[p+1]|c[p+2]<<8)&0x3ff for p in sorted(at) if 0xdc<=c[p]<=0xe1];real|=set(scripts[r])
ds=lambda x:0x1ff if x[3]|x[4]<<8==0x3ff else x[3]|x[4]<<8                          # 3FF: a place that leads nowhere
for m in range(7):real|={ds(x) for x in worlds.tables(worlds.dsfile('EventTable',m),8)[0]}
for q,r in stand.items():
    if q in real:say(f'number {q:X} stands for DS room {r}, but the game leads to {q:X} itself')
def same(where,ours,want,proxied=None):
    """ours: room number in the ROM; want: the DS's; proxied: the byte behind number 1C0"""
    global n;n+=1;got=stand.get(ours,512+proxied if ours==0x1c0 and proxied is not None else ours)
    if got!=want:say(f'{where} leads to {got:X}, on the DS to {want:X}')
# exits of the original's rooms: table at E50000
for r in range(0x1f0):
    E=play.exits(r);a,b=word(0x250000+2*r,rom),word(0x250002+2*r,rom)
    X=[rom[0x250000+p:0x250000+p+7] for p in range(a,b,7)]
    if r not in real:continue                                                     # nothing leads here (1EB: v0.36 had put a room of its own there)
    if len(X)!=len(E):say(f'room {r:X} has {len(X)} exits, on the DS {len(E)}');continue
    for i,(x,e) in enumerate(zip(X,E)):
        d=x[3]|(x[4]&1)<<8
        if e[4]<512:same(f'exit {i} of room {r:X}',d,e[4])
# places of the world maps
for m in range(7):
    i=rom[worlds.descriptor(m)+0x15];z=unlz(off(u(0x6ffc0+3*i)),rom);X=worlds.tables(z,7)[0];E=worlds.tables(worlds.dsfile('EventTable',m),8)[0]
    if len(X)!=len(E):say(f'map {m} has {len(X)} places, on the DS {len(E)}');continue
    for i,(x,e) in enumerate(zip(X,E)):same(f'place {i} of map {m}',x[3]|(x[4]&1)<<8,ds(e))
# room changes in the scripts, one after the other
for r in scripts:
    p=0x3cf9f0+3*event_id(r)
    try:_,_,c,at=parse(bytes(unlz(off(u(p)),rom)),snes_len)
    except Exception as x:say(f'script of {r:X} cannot be read');continue
    ours=[(c[q+1]|c[q+2]<<8)&0x1ff for q in sorted(at) if 0xdc<=c[q]<=0xe1]
    if len(ours)!=len(scripts[r]):
        if len(ours)<len(scripts[r]):say(f'script of {r:X}: {len(ours)} room changes, on the DS {len(scripts[r])}')
        continue
    for i,(a,b) in enumerate(zip(ours,scripts[r])):
        if b<512:same(f'room change {i} of script {r:X}',a,b)
        elif a!=0x1c0 and stand.get(a)!=b:say(f'room change {i} of script {r:X} leads to {a:X}, on the DS to {b:X}')
# every room of the original loads the script of the DS version, not the old one (the empty ones and the ones kept on purpose apart)
import story
for r in ROOMS:
    if r in getattr(story,'KEEP',()):continue
    p=0x3cf9f0+3*event_id(r)
    if rom[p:p+3]==SNES[p:p+3] and unlz(off(u(p)),rom)==unlz(u(p)&0x3fffff) :
        s=snes_event(r);_,_,c,at=parse(bytes(s))
        if any(c[q] in(0xbb,0xc0,0xc1,0xc2,0xc3,0xc4) for q in at):say(f'room {r:X} still has the original script, with texts')
print('PASS' if not bad else 'FAIL',n,'ways compared,',len(bad),'wrong; stand-ins',{f'{q:X}':r for q,r in stand.items()});sys.exit(bool(bad))
